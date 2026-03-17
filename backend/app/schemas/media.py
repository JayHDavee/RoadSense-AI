from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from datetime import datetime
from app.models.base import MediaType

class MediaFileResponse(BaseModel):
    id: UUID
    result_id: UUID
    s3_key: str
    media_type: MediaType
    gps_embed: Optional[str] = None
    timestamp_embed: Optional[datetime] = None
    hash_sha256: str
    
    class Config:
        from_attributes = True
