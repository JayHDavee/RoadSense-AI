import datetime
import random
import uuid
import hashlib
from app.db.session import SessionLocal
from app.models.base import (
    User, Engineer, Contractor, Project, RoadStretch, 
    TestAssignment, TestResult, FraudFlag, UserRole, ProjectStatus, TestType, TestStatus, AIVerificationStatus
)
from app.core.security import get_password_hash
from sqlalchemy import text

def seed_database():
    db = SessionLocal()
    
    # Reset database for fresh seed
    try:
        db.execute(text("TRUNCATE TABLE users, engineers, contractors, projects, road_stretches, test_assignments, test_results, media_files, fraud_flags, audit_logs CASCADE"))
        db.commit()
    except Exception as e:
        db.rollback()
        print(f"Truncate failed: {e}")

    # 1. Create Users (1 Govt, 2 Contractors, 3 Engineers)
    govt_user = User(name="Amit Shah (Admin)", email="admin@nhai.gov.in", password_hash=get_password_hash("password"), role=UserRole.govt_official)
    db.add(govt_user)

    contractor_users = [
        User(name="L&T Infrastructure", email="contact@lnt.com", password_hash=get_password_hash("password"), role=UserRole.contractor),
        User(name="Dilip Buildcon", email="info@dilipbuildcon.com", password_hash=get_password_hash("password"), role=UserRole.contractor)
    ]
    db.add_all(contractor_users)
    db.commit() # Commit to get IDs

    contractors = [
        Contractor(user_id=contractor_users[0].id, gstin="24AAACL1111A1Z5", company_name="L&T Infrastructure", quality_score=95.0),
        Contractor(user_id=contractor_users[1].id, gstin="24AAACD2222B2Z6", company_name="Dilip Buildcon", quality_score=88.0)
    ]
    db.add_all(contractors)
    db.commit()

    engineer_users = [
        User(name="Rajesh Kumar", email="rajesh@eval.com", password_hash=get_password_hash("password"), role=UserRole.engineer),
        User(name="Suresh Patel", email="suresh@eval.com", password_hash=get_password_hash("password"), role=UserRole.engineer),
        User(name="Anil Desai", email="anil@eval.com", password_hash=get_password_hash("password"), role=UserRole.engineer)
    ]
    db.add_all(engineer_users)
    db.commit()

    engineers = [
        Engineer(user_id=engineer_users[0].id, license_no="ENG-GJ-1001", fraud_risk_score=5.0),
        Engineer(user_id=engineer_users[1].id, license_no="ENG-GJ-1002", fraud_risk_score=15.0), # Slightly riskier
        Engineer(user_id=engineer_users[2].id, license_no="ENG-GJ-1003", fraud_risk_score=85.0)  # High risk engineer
    ]
    db.add_all(engineers)
    db.commit()

    # 2. Create Project & Road Stretch (SG Highway Ahmedabad)
    # Approx points from Sarkhej to Vaishnodevi Circle
    project = Project(
        name="SG Highway Six-Laning Upgradation",
        district="Ahmedabad",
        state="Gujarat",
        contractor_id=contractors[0].id,
        status=ProjectStatus.active,
        start_date=datetime.datetime.utcnow() - datetime.timedelta(days=100)
    )
    db.add(project)
    db.commit()

    # Approximate LineString for SG Highway (Lat, Lng) -> WKT is (Lng Lat)
    sg_highway_wkt = "LINESTRING(72.5036 22.9863, 72.5085 23.0125, 72.5186 23.0381, 72.5281 23.0645, 72.5401 23.0901, 72.5510 23.1167)"
    
    stretch = RoadStretch(
        project_id=project.id,
        geom=f"SRID=4326;{sg_highway_wkt}",
        length_km=15.0,
        segment_count=30,
        road_type="National Highway"
    )
    db.add(stretch)
    db.commit()

    # 3. Create 30 Assignments using our logic
    from app.services.assignment_engine import generate_test_assignments
    try:
        assignments = generate_test_assignments(db, str(stretch.id), interval_meters=500)  # Generates 30 tests
    except Exception as e:
        print(f"Error generating assignments: {e}")
        return

    # 4. Create Test Results (simulate completions and fraud)
    now = datetime.datetime.utcnow()
    for i, assignment in enumerate(assignments):
        # 20 completed, 10 pending
        if i < 20:
            assignment.status = TestStatus.completed
            
            # Simulate a result
            is_fraudulent = i % 2 == 0 # Every second completed is fraudulent
            
            # If fraudulent, simulate geo-drift or hash mismatch
            dev_meters = 150.0 if (is_fraudulent and i % 4 == 0) else random.uniform(2.0, 15.0)
            
            # Calculate mock actual point
            # We don't have PostGIS querying actual_point easily here for seed, we will just stub it in the same spot for visual purpose
            
            # Since assignment.assigned_point is WKB, let's just use a dummy point slightly offset for the seed script
            actual_wkt = f"SRID=4326;POINT(72.5186 {23.0381 + random.uniform(-0.01, 0.01)})"
            
            result = TestResult(
                assignment_id=assignment.id,
                actual_point=actual_wkt,
                deviation_meters=dev_meters,
                test_values={"thickness_mm": random.randint(180, 220), "compaction_pct": random.uniform(95.0, 99.0)},
                ai_verification_status=AIVerificationStatus.flagged if is_fraudulent else AIVerificationStatus.verified,
                submitted_at=now - datetime.timedelta(days=random.randint(0, 5)),
                is_tampered=False
            )
            db.add(result)
            db.flush()
            
            if is_fraudulent:
                flag = FraudFlag(
                    result_id=result.id,
                    flag_type="geo_drift" if dev_meters > 50 else "duplicate_media",
                    risk_score=random.uniform(60, 95),
                    details={"message": "System detected manipulation"}
                )
                db.add(flag)
    
    db.commit()
    print("Database seeding completed.")
    db.close()

if __name__ == "__main__":
    seed_database()
