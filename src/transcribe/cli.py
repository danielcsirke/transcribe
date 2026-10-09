import argparse
import sys
import time
from pathlib import Path

from dotenv import load_dotenv

from .providers import PROVIDERS, TranscriptionError


def log(msg: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def parse_args(argv=None) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        prog="transcribe", description="Transcribe audio files to text."
    )
    p.add_argument("files", nargs="+", type=Path, help="audio files to transcribe")
    p.add_argument("-p", "--provider", choices=sorted(PROVIDERS), default="deepgram")
    p.add_argument("-l", "--language", default="hu", help="language code (default: hu)")
    p.add_argument("-m", "--model", help="override the provider's default model")
    p.add_argument(
        "-o", "--out", type=Path, default=Path("transcripts"),
        help="output directory (default: transcripts/)",
    )
    p.add_argument("--overwrite", action="store_true", help="replace existing transcripts")
    return p.parse_args(argv)


def main(argv=None) -> int:
    load_dotenv()
    args = parse_args(argv)
    transcribe = PROVIDERS[args.provider]
    args.out.mkdir(parents=True, exist_ok=True)

    failures = 0
    for path in args.files:
        target = args.out / f"{path.stem}.txt"
        if not path.is_file():
            log(f"ERROR: {path} does not exist")
            failures += 1
            continue
        if target.exists() and not args.overwrite:
            log(f"Skipping {path.name}: {target} exists (use --overwrite)")
            continue

        log(f"Transcribing {path.name} with {args.provider} (language={args.language})...")
        start = time.time()
        try:
            text = transcribe(path, args.language, args.model)
        except TranscriptionError as e:
            log(f"ERROR: {e}")
            failures += 1
            continue
        except Exception as e:
            log(f"ERROR: {type(e).__name__}: {e}")
            failures += 1
            continue

        if not text or not text.strip():
            log(f"ERROR: empty transcript for {path.name}; check audio and language")
            failures += 1
            continue

        target.write_text(text, encoding="utf-8")
        log(f"Saved {target} ({len(text):,} chars, {time.time() - start:.1f}s)")

    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
