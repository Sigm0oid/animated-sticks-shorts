"""Text-to-speech generation and 24 fps RMS lip-sync envelope extraction."""

from __future__ import annotations

import asyncio
import math
import os
import shutil
import subprocess
import time
import wave
from pathlib import Path
from typing import List, Optional, Tuple

import numpy as np

from .config import DEFAULT_TTS_VOICES, VIDEO


def find_ffmpeg() -> str:
    """Return path to ffmpeg binary (system PATH first, then imageio-ffmpeg)."""
    system_ffmpeg = shutil.which("ffmpeg")
    if system_ffmpeg:
        return system_ffmpeg
    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception as exc:
        raise RuntimeError(
            "ffmpeg not found. Install ffmpeg or `pip install imageio-ffmpeg`."
        ) from exc


def find_ffprobe() -> Optional[str]:
    """Return path to ffprobe binary if installed."""
    return shutil.which("ffprobe")


def convert_to_wav(src_audio: Path, dst_wav: Path, sample_rate: int = 24000) -> Path:
    """Convert any audio file to clean mono PCM16 WAV via ffmpeg."""
    ffmpeg = find_ffmpeg()
    dst_wav.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        ffmpeg,
        "-y",
        "-i",
        str(src_audio),
        "-ac",
        "1",
        "-ar",
        str(sample_rate),
        "-c:a",
        "pcm_s16le",
        str(dst_wav),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"ffmpeg audio conversion failed: {res.stderr.strip()}")
    return dst_wav


def pad_wav_with_hold(wav_path: Path, tail_hold_sec: float = 0.55) -> Path:
    """Append gentle silence so the final takeaway beat gets a clean hold."""
    with wave.open(str(wav_path), "rb") as wf:
        params = wf.getparams()
        frames = wf.readframes(wf.getnframes())

    sample_rate = params.framerate
    sample_width = params.sampwidth
    channels = params.nchannels
    silence_frames = int(round(tail_hold_sec * sample_rate))
    silence_bytes = b"\x00" * (silence_frames * sample_width * channels)

    with wave.open(str(wav_path), "wb") as wf:
        wf.setparams(params)
        wf.writeframes(frames + silence_bytes)
    return wav_path


def get_wav_duration(wav_path: Path) -> float:
    """Return exact duration of a WAV file in seconds."""
    with wave.open(str(wav_path), "rb") as wf:
        return wf.getnframes() / float(wf.getframerate())


def _edge_tts_synthesize(text: str, out_mp3: Path, voice: str, rate: str) -> None:
    import edge_tts

    async def _run() -> None:
        communicate = edge_tts.Communicate(text=text, voice=voice, rate=rate)
        await communicate.save(str(out_mp3))

    asyncio.run(_run())


def _say_synthesize(text: str, out_aiff: Path, voice: str, rate: int) -> None:
    say_bin = shutil.which("say")
    if not say_bin:
        raise RuntimeError("macOS `say` command is not available.")
    cmd = [say_bin, "-v", voice, "-r", str(rate), "-o", str(out_aiff), text]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"`say` TTS failed: {res.stderr.strip()}")


def generate_voiceover(
    text: str,
    lang: str,
    output_wav: Path,
    *,
    voice: Optional[str] = None,
    rate: Optional[str] = None,
    tail_hold_sec: float = 0.55,
    retries: int = 1,
    allow_say_fallback: bool = True,
) -> Tuple[Path, str]:
    """Generate a clean, dry mono WAV voiceover for `en` or `ar`.

    Tries `edge-tts` first (with retry on transient 503/network errors).
    Falls back to macOS `say` only if enabled and edge-tts fails.
    Returns (wav_path, engine_used).
    """
    output_wav = Path(output_wav)
    output_wav.parent.mkdir(parents=True, exist_ok=True)
    cfg = DEFAULT_TTS_VOICES.get(lang, DEFAULT_TTS_VOICES["en"])
    edge_voice = voice or cfg["edge_voice"]
    edge_rate = rate or cfg["edge_rate"]

    tmp_mp3 = output_wav.with_suffix(".tmp.mp3")
    tmp_aiff = output_wav.with_suffix(".tmp.aiff")
    last_error: Optional[Exception] = None

    for attempt in range(retries + 1):
        try:
            _edge_tts_synthesize(text, tmp_mp3, edge_voice, edge_rate)
            if tmp_mp3.exists() and tmp_mp3.stat().st_size > 1000:
                convert_to_wav(tmp_mp3, output_wav)
                pad_wav_with_hold(output_wav, tail_hold_sec=tail_hold_sec)
                tmp_mp3.unlink(missing_ok=True)
                return output_wav, f"edge-tts:{edge_voice}"
        except Exception as exc:
            last_error = exc
            if attempt < retries:
                time.sleep(2.0)
        finally:
            tmp_mp3.unlink(missing_ok=True)

    if allow_say_fallback and shutil.which("say"):
        try:
            _say_synthesize(text, tmp_aiff, cfg["say_voice"], cfg["say_rate"])
            convert_to_wav(tmp_aiff, output_wav)
            pad_wav_with_hold(output_wav, tail_hold_sec=tail_hold_sec)
            tmp_aiff.unlink(missing_ok=True)
            return output_wav, f"macos-say:{cfg['say_voice']}"
        except Exception as exc:
            last_error = exc
        finally:
            tmp_aiff.unlink(missing_ok=True)

    raise RuntimeError(
        f"TTS failed for lang={lang!r} after retries. Never shipping mute video. Last error: {last_error}"
    )


def extract_rms_envelope(
    wav_path: Path,
    fps: int = VIDEO.fps,
) -> Tuple[List[float], List[str], float]:
    """Extract normalized 24 fps RMS amplitude envelope and mouth shapes.

    Mouth shape levels:
      - 'closed': silent / breath pause (smile)
      - 'small': soft syllable
      - 'medium': normal speech
      - 'wide': emphatic open vowel
    """
    with wave.open(str(wav_path), "rb") as wf:
        sample_rate = wf.getframerate()
        n_frames = wf.getnframes()
        sampwidth = wf.getsampwidth()
        n_channels = wf.getnchannels()
        raw = wf.readframes(n_frames)

    if sampwidth == 2:
        samples = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    elif sampwidth == 1:
        samples = (np.frombuffer(raw, dtype=np.uint8).astype(np.float32) - 128.0) / 128.0
    else:
        raise ValueError(f"Unsupported WAV sample width: {sampwidth}")

    if n_channels > 1:
        samples = samples.reshape(-1, n_channels).mean(axis=1)

    duration = len(samples) / float(sample_rate)
    total_video_frames = max(1, int(math.ceil(duration * fps)))
    samples_per_frame = max(1, int(round(sample_rate / float(fps))))

    rms_values: List[float] = []
    for i in range(total_video_frames):
        start = i * samples_per_frame
        end = min(len(samples), start + samples_per_frame)
        if start >= len(samples):
            rms_values.append(0.0)
        else:
            chunk = samples[start:end]
            rms_values.append(float(np.sqrt(np.mean(chunk * chunk))))

    # Normalize robustly against 95th percentile so quiet peaks don't distort lip-sync
    arr = np.array(rms_values, dtype=np.float32)
    ref = float(np.percentile(arr[arr > 0.002], 95)) if np.any(arr > 0.002) else 1.0
    ref = max(ref, 1e-4)
    norm = np.clip(arr / ref, 0.0, 1.25)

    # Light temporal smoothing for Flash-style readability
    smoothed: List[float] = []
    for i in range(len(norm)):
        prev_v = float(norm[i - 1]) if i > 0 else 0.0
        curr_v = float(norm[i])
        next_v = float(norm[i + 1]) if i + 1 < len(norm) else 0.0
        smoothed.append(0.2 * prev_v + 0.6 * curr_v + 0.2 * next_v)

    mouths: List[str] = []
    for v in smoothed:
        if v < 0.09:
            mouths.append("closed")
        elif v < 0.30:
            mouths.append("small")
        elif v < 0.62:
            mouths.append("medium")
        else:
            mouths.append("wide")

    return smoothed, mouths, duration
