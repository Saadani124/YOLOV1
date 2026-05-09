
import os
import uuid
import shutil
import traceback

from fastapi import APIRouter, UploadFile, File, HTTPException

from backend.config import UPLOAD_DIR, ALLOWED_EXTENSIONS, FFMPEG_AVAILABLE
from backend.store import transcriptions
from backend.utils import format_time
from backend.whisper_loader import model

router = APIRouter()


@router.post("/upload")
async def upload_video(file: UploadFile = File(...)):

    # ── Validate extension ────────────────────────────────────────────────────
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=(
                f"Unsupported file type '{ext}'. "
                f"Allowed: {', '.join(sorted(ALLOWED_EXTENSIONS))}"
            ),
        )

    # ── Save to disk ──────────────────────────────────────────────────────────
    video_id = str(uuid.uuid4())
    video_filename = f"{video_id}{ext}"
    video_path = os.path.join(UPLOAD_DIR, video_filename)

    try:
        with open(video_path, "wb") as buf:
            shutil.copyfileobj(file.file, buf)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to save file: {exc}") from exc

    # ── Guard: ffmpeg required ────────────────────────────────────────────────
    if not FFMPEG_AVAILABLE:
        if os.path.exists(video_path):
            os.remove(video_path)
        raise HTTPException(
            status_code=500,
            detail=(
                "ffmpeg is not installed. "
                "Install it with: winget install --id=Gyan.FFmpeg -e  "
                "— then restart your terminal."
            ),
        )

    # ── Transcribe
    try:
        print(f"Transcribing: {file.filename} …")
        result = model.transcribe(
            video_path,
            word_timestamps=True,
            verbose=False,
            fp16=False,
        )
        print(f"✓ Transcription complete: {file.filename}")
    except Exception as exc:
        print(f"\n{'=' * 60}")
        print(f"ERROR transcribing {file.filename}:")
        traceback.print_exc()
        print(f"{'=' * 60}\n")
        if os.path.exists(video_path):
            os.remove(video_path)
        raise HTTPException(status_code=500, detail=f"Transcription failed: {exc}") from exc

    #Process segments
    segments = []
    for seg in result.get("segments", []):
        seg_data = {
            "id": seg["id"],
            "start": seg["start"],
            "end": seg["end"],
            "start_formatted": format_time(seg["start"]),
            "end_formatted": format_time(seg["end"]),
            "text": seg["text"].strip(),
        }
        if "words" in seg:
            seg_data["words"] = [
                {
                    "word": w["word"].strip(),
                    "start": w["start"],
                    "end": w["end"],
                    "start_formatted": format_time(w["start"]),
                    "end_formatted": format_time(w["end"]),
                }
                for w in seg["words"]
            ]
        segments.append(seg_data)

    #Store result
    transcriptions[video_id] = {
        "segments": segments,
        "full_text": result.get("text", ""),
        "language": result.get("language", "unknown"),
        "video_path": video_path,
        "video_filename": video_filename,
        "original_name": file.filename,
    }

    return {
        "video_id": video_id,
        "message": "Video uploaded and transcribed successfully",
        "language": result.get("language", "unknown"),
        "full_text": result.get("text", ""),
        "segment_count": len(segments),
    }
