import os
import shutil
import tempfile
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent


def ensure_ffmpeg() -> str | None:
    """Locate ffmpeg on PATH, via FFMPEG_BIN, or inside repo-relative fallback folders."""
    found = shutil.which("ffmpeg")
    if found:
        return found

    candidate_dirs: list[Path] = []
    env_bin = os.environ.get("FFMPEG_BIN")
    if env_bin:
        env_path = Path(env_bin)
        candidate_dirs.append(env_path.parent if env_path.is_file() else env_path)

    candidate_dirs.extend([
        BASE_DIR / "tools" / "ffmpeg" / "bin",
        BASE_DIR / "ffmpeg" / "bin",
        BASE_DIR,
    ])

    exe_name = "ffmpeg.exe" if os.name == "nt" else "ffmpeg"
    for folder in candidate_dirs:
        exe = folder / exe_name
        if exe.is_file():
            os.environ["PATH"] = str(folder) + os.pathsep + os.environ.get("PATH", "")
            return str(exe)

    return None


# Ensure PATH is updated before Whisper loads its audio module
ensure_ffmpeg()

import whisper  # noqa: E402

_MODEL_CACHE: dict[str, Any] = {}


def get_model(model_size: str = "base"):
    if model_size not in _MODEL_CACHE:
        _MODEL_CACHE[model_size] = whisper.load_model(model_size)
    return _MODEL_CACHE[model_size]


def _materialize_audio(audio_input: Any) -> tuple[str, bool]:
    """Return (path_to_audio_file, should_delete_after)."""
    if isinstance(audio_input, (str, os.PathLike)):
        return str(audio_input), False

    suffix = ".wav"
    name = getattr(audio_input, "name", None)
    if name:
        ext = Path(name).suffix
        if ext:
            suffix = ext

    if hasattr(audio_input, "getvalue"):
        data = audio_input.getvalue()
    elif hasattr(audio_input, "read"):
        if hasattr(audio_input, "seek"):
            audio_input.seek(0)
        data = audio_input.read()
    else:
        raise TypeError(f"Unsupported audio input type: {type(audio_input).__name__}")

    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(data)
        return tmp.name, True


def transcribe_audio(
    audio_input: Any,
    model_size: str = "base",
    language: str | None = None,
) -> str:
    """Transcribe an uploaded file, live recording buffer, or audio path using Whisper."""
    if not ensure_ffmpeg():
        raise RuntimeError(
            "FFmpeg was not found. Install it on PATH (winget install Gyan.FFmpeg), "
            "set FFMPEG_BIN, or place ffmpeg.exe in tools/ffmpeg/bin/."
        )

    tmp_path, should_delete = _materialize_audio(audio_input)
    try:
        model = get_model(model_size)
        options: dict[str, Any] = {"fp16": False}
        if language:
            options["language"] = language
        result = model.transcribe(tmp_path, **options)
        return (result.get("text") or "").strip()
    finally:
        if should_delete and os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass