
import sys
import subprocess

import whisper

from backend.config import FFMPEG_PATH, FFMPEG_AVAILABLE

print("Loading Whisper model...")
model = whisper.load_model("base")
print("✓ Whisper model loaded")

if FFMPEG_PATH and FFMPEG_PATH != "ffmpeg":
    import numpy as np
    import whisper.audio

    _SR = whisper.audio.SAMPLE_RATE

    def _patched_load_audio(file: str, sr: int = _SR) -> "np.ndarray":
        """Call ffmpeg at the discovered path instead of the system default."""
        cmd = [
            FFMPEG_PATH,
            "-nostdin",
            "-threads", "0",
            "-i", file,
            "-f", "s16le",
            "-ac", "1",
            "-acodec", "pcm_s16le",
            "-ar", str(sr),
            "-",
        ]
        try:
            out = subprocess.run(
                cmd,
                capture_output=True,
                check=True,
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0,
            ).stdout
        except subprocess.CalledProcessError as exc:
            raise RuntimeError(
                f"ffmpeg error: {exc.stderr.decode(errors='replace')}"
            ) from exc

        return np.frombuffer(out, np.int16).flatten().astype(np.float32) / 32768.0

    whisper.audio.load_audio = _patched_load_audio
    print("✓ Whisper patched to use discovered ffmpeg binary")
