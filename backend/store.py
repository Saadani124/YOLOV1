"""
store.py
────────
In-memory transcription store shared across the application.

Structure of each entry:
    {
        "segments":        list[dict],   # Whisper segments with timestamps
        "full_text":       str,
        "language":        str,
        "video_path":      str,          # Absolute path on disk
        "video_filename":  str,          # <uuid>.<ext>
        "original_name":   str,          # Original filename from upload
    }
"""

from typing import Any

# Maps video_id (str UUID) → transcription data dict
transcriptions: dict[str, Any] = {}
