from pydantic import BaseModel
from typing import Optional, Dict, Any, List
from uuid import UUID
from datetime import datetime
from app.models.base import AIVerificationStatus

class PointInput(BaseModel):
    longitude: float
    latitude: float

class TestResultCreate(BaseModel):
    assignment_id: UUID
    actual_point: PointInput
    test_values: Dict[str, Any]

class PointResponse(BaseModel):
    type: str = "Point"
    coordinates: List[float]

class TestResultResponse(BaseModel):
    id: UUID
    assignment_id: UUID
    actual_point: Optional[PointResponse] = None
    deviation_meters: float
    test_values: Dict[str, Any]
    ai_verification_status: AIVerificationStatus
    submitted_at: datetime
    is_tampered: bool

    class Config:
        from_attributes = True
