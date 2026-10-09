"""Transcription backends. Each takes an audio path and returns the transcript text."""
import os
from pathlib import Path

OPENAI_MAX_MB = 25


class TranscriptionError(Exception):
    pass


def _require_key(name: str) -> str:
    key = os.getenv(name)
    if not key:
        raise TranscriptionError(f"{name} is not set (put it in .env or the environment).")
    return key


def openai_transcribe(path: Path, language: str, model: str | None) -> str:
    from openai import OpenAI

    size_mb = path.stat().st_size / (1024 * 1024)
    if size_mb > OPENAI_MAX_MB:
        raise TranscriptionError(
            f"{path.name} is {size_mb:.1f} MB, over OpenAI's {OPENAI_MAX_MB} MB limit. "
            "Re-encode at a lower bitrate or use --provider deepgram."
        )
    client = OpenAI(api_key=_require_key("OPENAI_API_KEY"))
    with path.open("rb") as f:
        text = client.audio.transcriptions.create(
            model=model or "whisper-1",
            file=f,
            language=language,
            response_format="text",
        )
    return text


def deepgram_transcribe(path: Path, language: str, model: str | None) -> str:
    from deepgram import DeepgramClient

    client = DeepgramClient(api_key=_require_key("DEEPGRAM_API_KEY"), timeout=900)
    response = client.listen.v1.media.transcribe_file(
        request=path.read_bytes(),
        model=model or "nova-3",
        language=language,
        smart_format=True,
    )
    return response.results.channels[0].alternatives[0].transcript


PROVIDERS = {
    "openai": openai_transcribe,
    "deepgram": deepgram_transcribe,
}
