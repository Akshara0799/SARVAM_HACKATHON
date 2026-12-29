"""Lip sync with MuseTalk 1.5.

This loads the official MuseTalk 1.5 weights, but finds and blends the face with
MediaPipe instead of MMPose, S3FD and BiSeNet. Those three are the parts of
MuseTalk that fail to install on current Python versions, Colab included.

The audio windowing and the UNet call follow MuseTalk's own inference code:
https://github.com/TMElyralab/MuseTalk (MIT License, Copyright (c) 2024 Tencent
Music Entertainment Group). See THIRD_PARTY.md.
"""

import json
import math
import subprocess
import urllib.request
import wave
from collections.abc import Callable, Iterator
from itertools import islice
from pathlib import Path

import cv2
import numpy as np

from .face import FaceTracker, blend, crop_box
from .media import FPS, MediaError

FACE_MODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/face_landmarker/"
    "face_landmarker/float16/1/face_landmarker.task"
)
SIZE = 256
SAMPLE_RATE = 16000
WHISPER_FPS = 50
# Whisper steps the model sees for one video frame: two video frames either side.
WINDOW = 10
CONTEXT = 4

Progress = Callable[[float, str], None]


class LipSyncError(RuntimeError):
    pass


def read_frames(video: Path) -> Iterator[np.ndarray]:
    capture = cv2.VideoCapture(str(video))
    try:
        while True:
            ok, frame = capture.read()
            if not ok:
                return
            yield frame
    finally:
        capture.release()


def read_wav(path: Path) -> np.ndarray:
    with wave.open(str(path)) as handle:
        layout = handle.getframerate(), handle.getnchannels(), handle.getsampwidth()
        if layout != (SAMPLE_RATE, 1, 2):
            raise LipSyncError("Lip sync needs 16 kHz mono 16-bit WAV audio.")
        data = handle.readframes(handle.getnframes())
    return np.frombuffer(data, np.int16).astype(np.float32) / 32768


def require_face(faces: list) -> None:
    seen = sum(face is not None for face in faces)
    if not faces or seen < len(faces) * 0.5:
        raise LipSyncError(
            "A face was visible in less than half of the video. "
            "Use a clip of one person facing the camera."
        )


def batched(items, size: int):
    iterator = iter(items)
    while batch := list(islice(iterator, size)):
        yield batch


class LipSync:
    """Loads the models once, then processes any number of videos."""

    def __init__(self, weights_dir: Path, batch_size: int | None = None):
        import torch
        from diffusers import AutoencoderKL, UNet2DConditionModel
        from huggingface_hub import hf_hub_download
        from transformers import WhisperFeatureExtractor, WhisperModel

        self.torch = torch
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.dtype = torch.float16 if self.device == "cuda" else torch.float32
        self.batch_size = batch_size or (16 if self.device == "cuda" else 4)

        weights_dir.mkdir(parents=True, exist_ok=True)
        face_model = weights_dir / "face_landmarker.task"
        if not face_model.exists():
            partial = face_model.with_suffix(".part")
            urllib.request.urlretrieve(FACE_MODEL_URL, partial)
            partial.rename(face_model)
        self.tracker = FaceTracker(face_model)

        cache = weights_dir / "huggingface"
        config, weights = (
            hf_hub_download("TMElyralab/MuseTalk", f"musetalkV15/{name}", cache_dir=cache)
            for name in ("musetalk.json", "unet.pth")
        )
        self.unet = UNet2DConditionModel(**json.loads(Path(config).read_text()))
        self.unet.load_state_dict(torch.load(weights, map_location="cpu", weights_only=True))
        self.vae = AutoencoderKL.from_pretrained("stabilityai/sd-vae-ft-mse", cache_dir=cache)
        self.whisper = WhisperModel.from_pretrained("openai/whisper-tiny", cache_dir=cache).encoder
        self.features = WhisperFeatureExtractor.from_pretrained(
            "openai/whisper-tiny", cache_dir=cache
        )
        for model in (self.unet, self.vae, self.whisper):
            model.to(self.device, self.dtype).eval().requires_grad_(False)

        position = torch.arange(WINDOW * 5).unsqueeze(1)
        scale = torch.exp(torch.arange(0, 384, 2) * (-math.log(10000.0) / 384))
        encoding = torch.zeros(1, WINDOW * 5, 384)
        encoding[0, :, 0::2] = torch.sin(position * scale)
        encoding[0, :, 1::2] = torch.cos(position * scale)
        self.position = encoding.to(self.device, self.dtype)

    def check(self, video: Path) -> None:
        """Stop early when there is no usable face, before any dubbing is paid for."""
        step = 5
        faces = self.tracker.track(islice(read_frames(video), 0, None, step), FPS / step)
        require_face(faces)

    def run(
        self,
        video: Path,
        speech: Path,
        target: Path,
        progress: Progress = lambda fraction, message: None,
    ) -> Path:
        """Redraw the mouth in `video` to match `speech`. Writes a video without sound.

        `video` must be 25 fps. Where it is longer than `speech`, the mouth rests.
        """
        progress(0.0, "Finding the face")
        faces = self.tracker.track(read_frames(video), FPS)
        require_face(faces)

        with self.torch.inference_mode():
            audio = self._audio_windows(read_wav(speech), len(faces))
            height, width = next(read_frames(video)).shape[:2]
            writer = subprocess.Popen(
                ["ffmpeg", "-loglevel", "error", "-y",
                 "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{width}x{height}",
                 "-r", str(FPS), "-i", "-",
                 "-c:v", "libx264", "-crf", "16", "-preset", "medium",
                 "-pix_fmt", "yuv420p", str(target)],
                stdin=subprocess.PIPE,
            )  # fmt: skip
            try:
                done = 0
                rows = zip(read_frames(video), faces, audio, strict=True)
                for batch in batched(rows, self.batch_size):
                    for frame in self._sync_batch(batch):
                        writer.stdin.write(frame.tobytes())
                    done += len(batch)
                    progress(0.1 + 0.9 * done / len(faces), "Matching the lips")
            finally:
                writer.stdin.close()
                failed = writer.wait()
        if failed:
            raise MediaError("FFmpeg could not write the lip-synced video.")
        return target

    def _audio_windows(self, samples: np.ndarray, frames: int):
        """One (50, 384) Whisper feature block for each video frame."""
        torch = self.torch
        needed = math.ceil(frames * SAMPLE_RATE / FPS)
        samples = np.pad(samples, (0, max(0, needed - len(samples))))[:needed]
        chunk = 30 * SAMPLE_RATE
        parts = []
        for start in range(0, len(samples), chunk):
            mel = self.features(
                samples[start : start + chunk], sampling_rate=SAMPLE_RATE, return_tensors="pt"
            ).input_features.to(self.device, self.dtype)
            states = self.whisper(mel, output_hidden_states=True).hidden_states
            parts.append(torch.stack(states, dim=2)[0])
        steps = WHISPER_FPS // FPS
        features = torch.cat(parts)[: frames * steps]
        before = features.new_zeros(CONTEXT, *features.shape[1:])
        after = features.new_zeros(WINDOW, *features.shape[1:])
        features = torch.cat([before, features, after])
        return [features[i * steps : i * steps + WINDOW].flatten(0, 1) for i in range(frames)]

    def _sync_batch(self, batch) -> list[np.ndarray]:
        torch = self.torch
        output = [frame for frame, _, _ in batch]
        jobs = []
        for index, (frame, face, sound) in enumerate(batch):
            box = crop_box(face, *frame.shape[:2]) if face else None
            if box:
                jobs.append((index, frame, face, box, sound))
        if not jobs:
            return output

        crops = []
        for _, frame, _, (x1, y1, x2, y2), _ in jobs:
            crop = cv2.resize(frame[y1:y2, x1:x2], (SIZE, SIZE), interpolation=cv2.INTER_LANCZOS4)
            crops.append(cv2.cvtColor(crop, cv2.COLOR_BGR2RGB))
        pixels = torch.from_numpy(np.stack(crops)).permute(0, 3, 1, 2)
        pixels = pixels.to(self.device, self.dtype) / 127.5 - 1
        # The model sees the face with its lower half hidden, plus the whole face
        # as a reference. Black is -1, as in MuseTalk's own preprocessing.
        masked = pixels.clone()
        masked[:, :, SIZE // 2 :] = -1

        factor = self.vae.config.scaling_factor
        latents = [self.vae.encode(x).latent_dist.mode() * factor for x in (masked, pixels)]
        sound = torch.stack([job[4] for job in jobs]) + self.position
        step = torch.zeros(1, device=self.device, dtype=torch.long)
        predicted = self.unet(torch.cat(latents, dim=1), step, encoder_hidden_states=sound).sample
        images = self.vae.decode(predicted / factor).sample
        images = ((images / 2 + 0.5).clamp(0, 1) * 255).round().byte()
        images = images.permute(0, 2, 3, 1).cpu().numpy()

        for (index, frame, face, box, _), image in zip(jobs, images, strict=True):
            output[index] = blend(frame, cv2.cvtColor(image, cv2.COLOR_RGB2BGR), face, box)
        return output
