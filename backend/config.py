
import os
import sys
import subprocess

# ── Upload directory ─────────────────────────────────────────────────────────
UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

# ── Allowed video extensions ─────────────────────────────────────────────────
ALLOWED_EXTENSIONS = {".mp4", ".avi", ".mov", ".mkv", ".webm", ".flv", ".wmv", ".m4v"}

# ── ffmpeg discovery ──────────────────────────────────────────────────────────
FFMPEG_PATH: str | None = None


def _find_ffmpeg() -> bool:
    global FFMPEG_PATH
    try:
        subprocess.run(
            ["ffmpeg", "-version"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0,
        )
        FFMPEG_PATH = "ffmpeg"
        print("✓ ffmpeg found (system)")
        return True
    except FileNotFoundError:
        pass

    # 2. imageio-ffmpeg bundled binary
    try:
        import imageio_ffmpeg  # type: ignore

        exe = imageio_ffmpeg.get_ffmpeg_exe()
        if os.path.exists(exe):
            FFMPEG_PATH = exe
            print(f"✓ ffmpeg found (imageio-ffmpeg): {exe}")
            return True
    except ImportError:
        pass

    # 3. Common Windows install locations
    candidates = [
        os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Links"),
        os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages"),
        r"C:\ffmpeg\bin",
        r"C:\Program Files\ffmpeg\bin",
    ]
    for base in candidates:
        direct = os.path.join(base, "ffmpeg.exe")
        if os.path.exists(direct):
            FFMPEG_PATH = direct
            print(f"✓ ffmpeg found: {direct}")
            return True
        if os.path.isdir(base):
            for root, _, files in os.walk(base):
                if "ffmpeg.exe" in files:
                    FFMPEG_PATH = os.path.join(root, "ffmpeg.exe")
                    print(f"✓ ffmpeg found: {FFMPEG_PATH}")
                    return True

    print("=" * 60)
    print("  ERROR: ffmpeg is NOT installed!")
    print("  Whisper needs ffmpeg to extract audio from videos.")
    print()
    print("  Install options:")
    print("    pip install imageio-ffmpeg          (easiest)")
    print("    winget install --id=Gyan.FFmpeg -e  (system-wide)")
    print("=" * 60)
    return False


FFMPEG_AVAILABLE: bool = _find_ffmpeg()
