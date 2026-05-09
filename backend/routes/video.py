
import os

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from backend.store import transcriptions

router = APIRouter()


@router.get("/video/{video_id}")
async def get_video(video_id: str):
    if video_id not in transcriptions:
        raise HTTPException(status_code=404, detail="Video not found.")

    video_path = transcriptions[video_id]["video_path"]
    if not os.path.exists(video_path):
        raise HTTPException(status_code=404, detail="Video file not found on disk.")

    return FileResponse(video_path, media_type="video/mp4")


@router.get("/transcript/{video_id}")
async def get_transcript(video_id: str):
    """Return the full transcription for a video."""
    if video_id not in transcriptions:
        raise HTTPException(status_code=404, detail="Video not found.")

    data = transcriptions[video_id]
    return {
        "video_id": video_id,
        "language": data["language"],
        "full_text": data["full_text"],
        "segments": data["segments"],
    }
