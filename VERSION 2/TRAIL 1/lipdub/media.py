"""FFmpeg helpers: probing, normalising, muxing and labelling."""

import json
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

FPS = 25


class MediaError(RuntimeError):
    pass


@dataclass(frozen=True)
class MediaInfo:
    duration: float
    width: int
    height: int
    has_audio: bool


def run_ffmpeg(*args: str | Path) -> None:
    command = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *map(str, args)]
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode:
        raise MediaError(f"FFmpeg failed: {result.stderr.strip()[-600:]}")


def probe(path: Path) -> MediaInfo:
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(path)],
        capture_output=True,
        text=True,
    )
    if result.returncode:
        raise MediaError(f"{path.name} is not a readable media file.")
    data = json.loads(result.stdout)
    streams = data.get("streams", [])
    video = next((s for s in streams if s["codec_type"] == "video"), {})
    return MediaInfo(
        duration=float(data["format"].get("duration", 0)),
        width=int(video.get("width", 0)),
        height=int(video.get("height", 0)),
        has_audio=any(s["codec_type"] == "audio" for s in streams),
    )


def normalise_video(source: Path, target: Path, max_height: int = 1080) -> Path:
    """Convert to 25 fps H.264, the frame rate both lip sync models were trained on."""
    run_ffmpeg(
        "-i", source,
        "-vf", f"fps={FPS},scale=-2:'min({max_height},trunc(ih/2)*2)',format=yuv420p",
        "-c:v", "libx264", "-crf", "16", "-preset", "veryfast",
        "-c:a", "aac", "-ar", "48000", "-b:a", "192k",
        "-movflags", "+faststart", target,
    )  # fmt: skip
    return target


def speech_wav(source: Path, target: Path) -> Path:
    """16 kHz mono WAV, the input format of the lip sync models and speech to text."""
    run_ffmpeg("-i", source, "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", target)
    return target


def extend_video(source: Path, duration: float, target: Path) -> Path:
    """Lengthen the picture to fit a longer dub, by playing the ending back and forth.

    A frozen last frame looks broken, while a few seconds in reverse are hard to
    notice on a person who is sitting and talking.
    """
    length = probe(source).duration
    tail = min(duration - length, length, 5.0)
    repeats = int((duration - length) / tail) + 1
    # Backwards, then forwards again, and so on, so that every join is smooth.
    parts = "".join(f"[{'r' if i % 2 == 0 else 'f'}{i}]" for i in range(repeats))
    split = "".join(f"[s{i}]" for i in range(repeats))
    graph = [f"[0:v]split={repeats + 1}[whole]{split}"]
    for i in range(repeats):
        reverse = ",reverse" if i % 2 == 0 else ""
        name = "r" if i % 2 == 0 else "f"
        graph.append(
            f"[s{i}]trim=start={length - tail:.3f},setpts=PTS-STARTPTS{reverse}[{name}{i}]"
        )
    graph.append(f"[whole]{parts}concat=n={repeats + 1}:v=1:a=0[v]")
    run_ffmpeg(
        "-i", source, "-filter_complex", ";".join(graph), "-map", "[v]", "-an",
        "-t", f"{duration:.3f}", "-r", str(FPS),
        "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", "-pix_fmt", "yuv420p", target,
    )  # fmt: skip
    return target


def split_wav(source: Path, out_dir: Path, seconds: int = 28) -> list[Path]:
    """Cut speech into pieces short enough for the real-time speech to text API."""
    out_dir.mkdir(parents=True, exist_ok=True)
    run_ffmpeg(
        "-i", source, "-f", "segment", "-segment_time", str(seconds),
        "-c:a", "pcm_s16le", out_dir / "part_%03d.wav",
    )  # fmt: skip
    return sorted(out_dir.glob("part_*.wav"))


def mux(video: Path, audio: Path, target: Path, label: str = "") -> Path:
    """Join the synced picture and the dubbed sound, and record that it is a dub.

    The output keeps the full length of the picture. If the dub is shorter, the
    end is silent. The lip sync step already made the picture as long as the dub.
    """
    run_ffmpeg(
        "-i", video, "-i", audio,
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy", "-af", "apad", "-c:a", "aac", "-ar", "48000", "-b:a", "192k",
        "-t", f"{probe(video).duration:.3f}",
        "-metadata", f"comment={label}",
        "-movflags", "+faststart", target,
    )  # fmt: skip
    return target


def side_by_side(left: Path, right: Path, target: Path) -> Path:
    """Original on the left, dub on the right, with the dub's sound."""
    run_ffmpeg(
        "-i", left, "-i", right,
        "-filter_complex",
        "[0:v]scale=-2:540,setsar=1,tpad=stop_mode=clone:stop_duration=30[a];"
        "[1:v]scale=-2:540,setsar=1[b];[a][b]hstack=shortest=1[v]",
        "-map", "[v]", "-map", "1:a:0",
        "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p",
        "-c:a", "copy", "-movflags", "+faststart", target,
    )  # fmt: skip
    return target


def srt_to_vtt(srt: str) -> str:
    """Browsers only show WebVTT subtitles."""
    body = srt.lstrip("\ufeff").replace("\r\n", "\n").strip()
    body = re.sub(r"(\d{2}:\d{2}:\d{2}),(\d{3})", r"\1.\2", body)
    return f"WEBVTT\n\n{body}\n"


def srt_text(srt: str) -> str:
    """The spoken words of a subtitle file, without numbers and timings."""
    lines = srt.lstrip("\ufeff").replace("\r\n", "\n").split("\n")
    return " ".join(
        line.strip()
        for line in lines
        if line.strip() and "-->" not in line and not line.strip().isdigit()
    )
