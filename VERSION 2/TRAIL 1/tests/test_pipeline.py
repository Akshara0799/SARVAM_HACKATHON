"""Runs the pipeline on a generated clip. Needs FFmpeg, but no GPU, key or network."""

import shutil
import subprocess

import pytest

from lipdub import media, pipeline
from lipdub.sarvam import DubFiles

SRT = "1\r\n00:00:00,000 --> 00:00:01,500\r\nनमस्ते दुनिया\r\n"


def make_clip(path, seconds=2.0, rate=30, audio=True):
    sound = ["-f", "lavfi", "-i", f"sine=frequency=220:duration={seconds}"] if audio else []
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y",
         "-f", "lavfi", "-i", f"testsrc=size=321x241:rate={rate}:duration={seconds}",
         *sound, "-pix_fmt", "yuv444p", str(path)],
        check=True,
    )  # fmt: skip
    return path


def make_wav(path, seconds):
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-f", "lavfi",
         "-i", f"sine=frequency=440:sample_rate=48000:duration={seconds}", str(path)],
        check=True,
    )  # fmt: skip
    return path


class FakeDubber:
    def __init__(self, seconds):
        self.seconds = seconds

    def dub(self, video, out_dir, targets, source, register, progress):
        results = {}
        for lang in targets:
            folder = out_dir / lang
            folder.mkdir(parents=True)
            wav = make_wav(folder / "dub.wav", self.seconds)
            subtitles = folder / "subtitles.srt"
            subtitles.write_text(SRT, encoding="utf-8")
            results[lang] = DubFiles(wav, wav, subtitles)
        return results

    def transcribe(self, wav, language):
        return "नमस्ते, दुनिया!"


class FakeLipSync:
    def check(self, video):
        assert media.probe(video).width

    def run(self, video, speech, target, progress):
        assert media.probe(video).duration + 0.1 >= media.probe(speech).duration
        shutil.copy(video, target)
        return target


@pytest.mark.parametrize("dub_seconds", [1.5, 2.0, 3.7])
def test_full_run(tmp_path, dub_seconds):
    clip = make_clip(tmp_path / "clip.mp4")
    out = tmp_path / "out"
    steps = []
    results = pipeline.run(
        clip, out, ["hi-IN", "ta-IN"], FakeDubber(dub_seconds), FakeLipSync(),
        progress=lambda fraction, message: steps.append(fraction),
    )  # fmt: skip

    assert [r.language for r in results] == ["hi-IN", "ta-IN"]
    for result in results:
        info = media.probe(out / result.video)
        assert info.has_audio
        # Never cut the speaker off, and never cut the dub off.
        assert info.duration == pytest.approx(max(2.0, dub_seconds), abs=0.15)
        assert result.speech_match == 1.0
        assert (out / result.comparison).exists()
        assert (out / result.subtitles_vtt).read_text(encoding="utf-8").startswith("WEBVTT\n\n1\n")
    assert steps == sorted(steps)
    assert steps[-1] == 1.0


def test_no_face_stops_before_paying_for_a_dub(tmp_path):
    class NoFace(FakeLipSync):
        def check(self, video):
            raise RuntimeError("no face")

    class PaidDubber:
        def dub(self, *args):
            raise AssertionError("Sarvam was called")

    clip = make_clip(tmp_path / "clip.mp4")
    with pytest.raises(RuntimeError, match="no face"):
        pipeline.run(clip, tmp_path / "out", ["hi-IN"], PaidDubber(), NoFace())


def test_lip_sync_failure_still_delivers_the_dub(tmp_path):
    class Broken(FakeLipSync):
        def run(self, video, speech, target, progress):
            if "ta-IN" in str(target):
                raise RuntimeError("out of memory")
            return super().run(video, speech, target, progress)

    clip = make_clip(tmp_path / "clip.mp4")
    out = tmp_path / "out"
    hindi, tamil = pipeline.run(clip, out, ["hi-IN", "ta-IN"], FakeDubber(2), Broken())
    assert hindi.lipsynced and hindi.warning is None
    assert not tamil.lipsynced and "out of memory" in tamil.warning
    assert media.probe(out / tamil.video).has_audio


def test_own_audio_needs_no_sarvam(tmp_path):
    clip = make_clip(tmp_path / "clip.mp4")
    wav = make_wav(tmp_path / "mine.wav", 2)
    [result] = pipeline.run(clip, tmp_path / "out", ["hi-IN"], own_audio=wav)
    assert not result.lipsynced


def test_normalise_makes_25_fps_and_even_sizes(tmp_path):
    clip = make_clip(tmp_path / "clip.mp4")
    fixed = media.normalise_video(clip, tmp_path / "fixed.mp4")
    info = media.probe(fixed)
    assert (info.width % 2, info.height % 2) == (0, 0)
    rate = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries",
         "stream=r_frame_rate", "-of", "csv=p=0", str(fixed)],
        capture_output=True, text=True,
    ).stdout.strip()  # fmt: skip
    assert rate == "25/1"


def test_rejects_long_and_silent_videos(tmp_path):
    with pytest.raises(media.MediaError, match="limit"):
        pipeline.prepare(make_clip(tmp_path / "a.mp4"), tmp_path / "out", max_seconds=1)
    with pytest.raises(media.MediaError, match="no sound"):
        pipeline.prepare(make_clip(tmp_path / "b.mp4", audio=False), tmp_path / "out", 60)
