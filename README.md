# transcribe

Small command-line tool that transcribes audio files using Deepgram (Nova-3) or OpenAI Whisper. Defaults to Hungarian (`hu`).

## Setup

```bash
python -m venv venv
source venv/bin/activate
pip install -e .
cp .env.example .env   # then add your API key(s)
```

## Usage

```bash
transcribe recording.mp3                       # Deepgram, Hungarian
transcribe a.mp3 b.ogg -o out/                 # several files, custom output dir
transcribe talk.ogg -p openai -l en            # OpenAI Whisper, English
transcribe talk.ogg -m nova-2 --overwrite      # different model, replace existing
```

Each input `name.ext` produces `transcripts/name.txt`. Existing transcripts are skipped unless `--overwrite` is given. The exit code is non-zero if any file failed.

| Option | Meaning |
|---|---|
| `-p, --provider` | `deepgram` (default) or `openai` |
| `-l, --language` | language code, default `hu` |
| `-m, --model` | override the provider default (`nova-3` / `whisper-1`) |
| `-o, --out` | output directory, default `transcripts/` |
| `--overwrite` | replace existing transcripts |

## Notes

- OpenAI rejects files over 25 MB; use Deepgram or re-encode at a lower bitrate.
- Keys are read from `.env` or the environment (`DEEPGRAM_API_KEY`, `OPENAI_API_KEY`). Never commit `.env`.
- Audio files and transcripts are git-ignored.

## License

All rights reserved. See [LICENSE](LICENSE).
