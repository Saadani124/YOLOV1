
from pydantic import BaseModel


class SearchRequest(BaseModel):
    video_id: str
    query: str
