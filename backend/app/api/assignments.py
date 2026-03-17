from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, date
from uuid import UUID

from app.api import deps
from app.models.base import TestAssignment, User, TestStatus
from app.schemas.assignment import TestAssignmentResponse, GenerateAssignmentRequest
from app.services import assignment_engine

router = APIRouter()

@router.post("/generate", response_model=List[TestAssignmentResponse])
def generate_assignments(
    request: GenerateAssignmentRequest,
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_active_govt)
):
    """
    Generate randomized test assignments along a road stretch.
    Only Govt Officials can trigger this.
    """
    try:
        assignments = assignment_engine.generate_test_assignments(
            db=db, 
            stretch_id=str(request.stretch_id), 
            interval_meters=request.interval_meters
        )
        return assignments
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/{engineer_id}", response_model=List[TestAssignmentResponse])
def get_todays_assignments(
    engineer_id: UUID,
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_user)
):
    """
    Get today's test assignments for a specific engineer.
    RBAC: Engineers can only see their own.
    """
    if current_user.role.value == 'engineer' and current_user.engineers[0].id != engineer_id: # Assuming relation engineers exists
        raise HTTPException(status_code=403, detail="Not authorized to view these assignments")
        
    today = date.today()
    assignments = db.query(TestAssignment).filter(
        TestAssignment.engineer_id == engineer_id,
        func.date(TestAssignment.assigned_at) == today
    ).all()
    
    # We need to extract coordinates from WKB for the Pydantic PointResponse Model
    for assignment in assignments:
        if assignment.assigned_point:
            from shapely.wkb import loads
            # geoalchemy2 returns WKBElement, get the point
            geom = loads(bytes(assignment.assigned_point.data))
            assignment.assigned_point = {"type": "Point", "coordinates": [geom.x, geom.y]}
            
    return assignments

@router.put("/{id}/start")
def start_assignment(
    id: UUID, 
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_active_engineer)
):
    """
    Mark an assignment as started.
    """
    assignment = db.query(TestAssignment).filter(TestAssignment.id == id).first()
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")
        
    if current_user.engineers[0].id != assignment.engineer_id:
        raise HTTPException(status_code=403, detail="Not your assignment")
        
    assignment.status = TestStatus.in_progress
    db.commit()
    return {"message": "Test started", "status": assignment.status}
