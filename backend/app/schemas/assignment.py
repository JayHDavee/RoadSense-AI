from pydantic import BaseModel
from typing import Optional, List
from uuid import UUID
from datetime import datetime
from app.models.base import TestType, TestStatus

class TestAssignmentBase(BaseModel):
    stretch_id: UUID
    engineer_id: UUID
    test_type: TestType
    assigned_at: datetime
    deadline: datetime
    status: TestStatus

class PointResponse(BaseModel):
    type: str = "Point"
    coordinates: List[float]

class TestAssignmentResponse(TestAssignmentBase):
    id: UUID
    assigned_point: Optional[PointResponse] = None

    class Config:
        from_attributes = True

class GenerateAssignmentRequest(BaseModel):
    stretch_id: UUID
    interval_meters: int = 100
