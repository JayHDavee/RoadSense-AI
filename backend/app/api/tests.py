from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from sqlalchemy import text
from datetime import datetime
from uuid import UUID

from app.api import deps
from app.models.base import TestAssignment, TestResult, User, TestStatus
from app.schemas.test_result import TestResultCreate, TestResultResponse

router = APIRouter()

@router.post("/", response_model=TestResultResponse)
def submit_test_result(
    result_in: TestResultCreate,
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_active_engineer)
):
    """
    Submit a field test result.
    Enforces Geo-fencing rules (distance < 50m) from assigned point.
    """
    assignment = db.query(TestAssignment).filter(TestAssignment.id == result_in.assignment_id).first()
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")
        
    if current_user.engineers[0].id != assignment.engineer_id:
        raise HTTPException(status_code=403, detail="Not your assignment")
        
    if assignment.status == TestStatus.completed:
        raise HTTPException(status_code=400, detail="Assignment already completed")

    # Construct the EWKT literal for the submitted point
    actual_point_wkt = f"SRID=4326;POINT({result_in.actual_point.longitude} {result_in.actual_point.latitude})"
    
    # Calculate geographical distance using PostGIS geography casting to get meters
    # Wait, assignment.assigned_point is WKB. We will use SQL to compute it precisely.
    dist_query = text('''
        SELECT ST_Distance(
            ST_GeomFromEWKT(:actual)::geography, 
            assigned_point::geography
        ) 
        FROM test_assignments 
        WHERE id = :assign_id
    ''')
    
    deviation_meters = db.execute(
        dist_query,
        {"actual": actual_point_wkt, "assign_id": str(assignment.id)}
    ).scalar()

    if deviation_meters is None:
        raise HTTPException(status_code=500, detail="Could not calculate distance")

    if deviation_meters > 50.0:
        # Geo-fence violation, handle appropriately (e.g. rejection or logging a fraud flag)
        # For strictness, if more than 50 meters, we reject submission entirely.
        raise HTTPException(status_code=400, detail=f"Geo-fence violation. You are {deviation_meters:.2f}m away from the assigned spot. Must be < 50m.")

    # Create TestResult using EWKT since SQLAlchemy maps it this way
    test_result = TestResult(
        assignment_id=assignment.id,
        actual_point=actual_point_wkt,
        deviation_meters=deviation_meters,
        test_values=result_in.test_values,
        submitted_at=datetime.utcnow(),
        is_tampered=False
        # signature_hash will be updated asynchronously if media processing is needed
    )
    db.add(test_result)
    
    assignment.status = TestStatus.completed
    
    db.commit()
    db.refresh(test_result)
    
    # Convert WKB back to GeoJSON-like list for response
    if test_result.actual_point:
        from shapely.wkb import loads
        geom = loads(bytes(test_result.actual_point.data))
        test_result.actual_point = {"type": "Point", "coordinates": [geom.x, geom.y]}
        
    # Kick off Celery task here for YOLOv8 Fraud inference later (in next steps)
    
    return test_result
