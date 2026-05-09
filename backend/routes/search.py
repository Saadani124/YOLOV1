
from fastapi import APIRouter, HTTPException

from backend.models import SearchRequest
from backend.store import transcriptions

router = APIRouter()


@router.post("/search")
async def search_video(request: SearchRequest):
    """Search through the transcription for matching content."""

    if request.video_id not in transcriptions:
        raise HTTPException(status_code=404, detail="Video not found. Please upload again.")

    data = transcriptions[request.video_id]
    query = request.query.lower().strip()

    if not query:
        raise HTTPException(status_code=400, detail="Search query cannot be empty.")

    results = []

    # ── Exact segment match ───────────────────────────────────────────────────
    for segment in data["segments"]:
        if query not in segment["text"].lower():
            continue

        match = {
            "segment_id": segment["id"],
            "start": segment["start"],
            "end": segment["end"],
            "start_formatted": segment["start_formatted"],
            "end_formatted": segment["end_formatted"],
            "text": segment["text"],
            "match_type": "segment",
        }

        # Refine to word-level timestamp when possible
        if "words" in segment:
            query_words = query.split()
            words = segment["words"]
            for i in range(len(words)):
                window = " ".join(w["word"].lower() for w in words[i : i + len(query_words) + 5])
                if query in window:
                    match["precise_start"] = words[i]["start"]
                    match["precise_start_formatted"] = words[i]["start_formatted"]
                    match["match_type"] = "word"
                    break

        results.append(match)
    if not results:
        query_words = query.split()
        threshold = max(1, len(query_words) // 2)
        for segment in data["segments"]:
            text_lower = segment["text"].lower()
            matched = [w for w in query_words if w in text_lower]
            if len(matched) >= threshold:
                results.append({
                    "segment_id": segment["id"],
                    "start": segment["start"],
                    "end": segment["end"],
                    "start_formatted": segment["start_formatted"],
                    "end_formatted": segment["end_formatted"],
                    "text": segment["text"],
                    "match_type": "partial",
                    "matched_words": matched,
                })

    return {
        "query": request.query,
        "result_count": len(results),
        "results": results,
        "full_text": data["full_text"],
    }
