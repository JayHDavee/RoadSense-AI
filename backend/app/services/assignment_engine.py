from sqlalchemy.orm import Session
from sqlalchemy import text
from app.models.base import TestAssignment, RoadStretch, Engineer, TestType
from datetime import datetime, timedelta
import random

def generate_test_assignments(db: Session, stretch_id: str, interval_meters: int = 100):
    stretch = db.query(RoadStretch).filter(RoadStretch.id == stretch_id).first()
    if not stretch:
        raise ValueError("Road stretch not found")
        
    engineers = db.query(Engineer).all()
    if not engineers:
        raise ValueError("No engineers available for assignment")
    engineer_ids = [e.id for e in engineers]
    
    # Calculate the number of segments
    # length_km -> meters
    total_length_meters = stretch.length_km * 1000
    num_segments = int(total_length_meters // interval_meters)
    
    test_types = [t for t in TestType]
    
    assignments = []
    
    for i in range(num_segments):
        # Calculate start and end fraction (0 to 1) along the linestring
        start_fraction = (i * interval_meters) / total_length_meters
        end_fraction = ((i + 1) * interval_meters) / total_length_meters
        
        # Pick a random point between start and end fraction
        random_fraction = start_fraction + random.uniform(0, end_fraction - start_fraction)
        
        # Use PostGIS ST_LineInterpolatePoint to get the exact coordinate inside the database
        point_geom_expr = text(f"ST_SetSRID(ST_LineInterpolatePoint(':geom'::geometry, {random_fraction}), 4326)")
        # Actually it's better to calculate the exact Geometry directly but since geom is in DB...
        
        # Assign engineer in round-robin fashion
        engineer_id = engineer_ids[i % len(engineer_ids)]
        
        assigned_point_sql = f"ST_LineInterpolatePoint((SELECT geom FROM road_stretches WHERE id = '{stretch_id}'), {random_fraction})"

        assignment = TestAssignment(
            stretch_id=stretch.id,
            engineer_id=engineer_id,
            test_type=test_types[i % len(test_types)],
            deadline=datetime.utcnow() + timedelta(hours=4)
        )
        # We must insert this directly because SQLAlchemy object requires string EWKT for geometry
        db.add(assignment)
        db.flush() # To get the assignment ID
        
        # Update the geom using SQL
        update_sql = text(f"UPDATE test_assignments SET assigned_point = {assigned_point_sql} WHERE id = :id")
        db.execute(
            update_sql,
            {"id": assignment.id}
        )
        
        assignments.append(assignment)
        
    db.commit()
    return assignments
