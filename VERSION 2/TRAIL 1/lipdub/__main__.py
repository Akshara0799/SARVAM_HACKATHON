"""Command line: python -m lipdub clip.mp4 --to hi-IN ta-IN"""

import argparse
import sys
from pathlib import Path

from .config import load_settings
from .languages import REGISTERS, TARGET_LANGUAGES
from .pipeline import run
from .sarvam import SarvamDubber


def main() -> int:
    parser = argparse.ArgumentParser(prog="lipdub", description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("--to", nargs="+", required=True, metavar="LANG",
                        help=f"target languages: {', '.join(TARGET_LANGUAGES)}")  # fmt: skip
    parser.add_argument("--from", dest="source", default="auto", metavar="LANG",
                        help="source language. Setting it is more reliable than auto")  # fmt: skip
    parser.add_argument("--register", choices=REGISTERS, default="modern-colloquial")
    parser.add_argument("--out", type=Path, default=Path("output"))
    parser.add_argument("--no-lipsync", action="store_true", help="only change the voice")
    parser.add_argument("--audio", type=Path, help="use this dubbed audio instead of Sarvam")
    parser.add_argument("--job-id", help="reuse an earlier Sarvam job, at no extra cost")
    args = parser.parse_args()
    settings = load_settings()

    last = ""

    def show(fraction: float, message: str) -> None:
        nonlocal last
        line = f"{fraction:4.0%}  {message}"
        if line != last:
            print(line, flush=True)
            last = line

    try:
        dubber = None if args.audio else SarvamDubber(settings.sarvam_api_key)
        lipsync = None
        if settings.lipsync and not args.no_lipsync:
            print("Loading the lip sync models (about 4 GB to download the first time)")
            from .lipsync import LipSync

            lipsync = LipSync(settings.weights_dir)
        results = run(
            args.video, args.out / args.video.stem, args.to, dubber, lipsync,
            source_language=args.source, register=args.register,
            max_seconds=settings.max_seconds, own_audio=args.audio,
            sarvam_job_id=args.job_id, progress=show,
        )  # fmt: skip
    except (RuntimeError, ValueError, ImportError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    for result in results:
        match = "" if result.speech_match is None else f"  speech match {result.speech_match:.0%}"
        print(f"{result.language}: {args.out / args.video.stem / result.video}{match}")
        if result.warning:
            print(f"{result.language}: {result.warning}", file=sys.stderr)
    missing = set(args.to) - {result.language for result in results}
    if missing:
        print(f"Sarvam could not dub: {', '.join(sorted(missing))}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
