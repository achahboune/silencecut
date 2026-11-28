from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List
import io
import wave
import contextlib

app = FastAPI(title="SilenceCut API", version="1.0.0")


@app.get("/health", summary="Health check")
async def health_check():
    """Simple health endpoint."""
    return {"status": "ok"}


class CutResult(BaseModel):
    original_duration: float
    trimmed_duration: float
    silence_removed_seconds: float
    message: str


def _detect_silence(audio_bytes: bytes, threshold: int = 500, min_silence_ms: int = 200) -> List[tuple]:
    """
    Very naive silence detection.
    Returns list of (start_ms, end_ms) intervals that are considered silence.
    """
    with contextlib.closing(wave.open(io.BytesIO(audio_bytes), "rb")) as wf:
        framerate = wf.getframerate()
        n_frames = wf.getnframes()
        sample_width = wf.getsampwidth()
        n_channels = wf.getnchannels()
        raw = wf.readframes(n_frames)

    # Convert bytes to amplitude values (signed)
    import struct

    fmt = "<" + ("h" if sample_width == 2 else "b") * n_frames * n_channels
    samples = struct.unpack(fmt, raw)

    # Mono mix
    if n_channels > 1:
        samples = [sum(samples[i : i + n_channels]) / n_channels for i in range(0, len(samples), n_channels)]

    silence_intervals = []
    current_silence_start = None
    for i, amp in enumerate(samples):
        if abs(amp) < threshold:
            if current_silence_start is None:
                current_silence_start = i
        else:
            if current_silence_start is not None:
                duration_ms = (i - current_silence_start) * 1000 / framerate
                if duration_ms >= min_silence_ms:
                    start_ms = current_silence_start * 1000 / framerate
                    end_ms = i * 1000 / framerate
                    silence_intervals.append((start_ms, end_ms))
                current_silence_start = None

    # Handle trailing silence
    if current_silence_start is not None:
        duration_ms = (len(samples) - current_silence_start) * 1000 / framerate
        if duration_ms >= min_silence_ms:
            start_ms = current_silence_start * 1000 / framerate
            end_ms = len(samples) * 1000 / framerate
            silence_intervals.append((start_ms, end_ms))

    return silence_intervals


@app.post("/cut", response_model=CutResult, summary="Demo endpoint: remove silence from an audio file")
async def cut_silence(file: UploadFile = File(...)):
    """
    Accepts a WAV audio file, performs a very simple silence detection,
    and returns statistics about the amount of silence that would be removed.
    The endpoint does **not** return a new audio file to keep the demo lightweight.
    """
    if file.content_type != "audio/wav":
        raise HTTPException(status_code=415, detail="Only WAV files are supported in this demo.")

    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Empty file.")

    # Get total duration
    with contextlib.closing(wave.open(io.BytesIO(content), "rb")) as wf:
        frames = wf.getnframes()
        rate = wf.getframerate()
        total_seconds = frames / float(rate)

    silences = _detect_silence(content)
    silence_seconds = sum((end - start) / 1000.0 for start, end in silences)
    trimmed_seconds = max(total_seconds - silence_seconds, 0)

    result = CutResult(
        original_duration=round(total_seconds, 2),
        trimmed_duration=round(trimmed_seconds, 2),
        silence_removed_seconds=round(silence_seconds, 2),
        message="Silence detection completed. In a full implementation, the returned file would have these silences removed."
    )
    return JSONResponse(content=result.dict())
