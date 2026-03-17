import logging
import hashlib
from app.worker import celery_app
from app.db.session import SessionLocal
from app.models.base import TestResult, MediaFile, FraudFlag, FlagStatus
from app.services import storage
from sqlalchemy import func

logger = logging.getLogger(__name__)

# Mock implementation of YOLO inference
def detect_equipment_in_media(media_id: str, db) -> dict:
    """
    Downloads media from S3, passes it to YOLOv8, detects road construction equipment.
    In MVP this is a STUB simulating 90% confidence of finding equipment.
    """
    import random
    confidence = random.uniform(0.6, 0.99)
    equipment_found = confidence > 0.7 
    return {
        "equipment_found": equipment_found,
        "confidence": confidence,
        "equipment_list": ["roller", "paver"] if equipment_found else []
    }

def check_duplicate_video(media: MediaFile, db) -> bool:
    """
    Checks if this exact video hash has been uploaded before across the entire platform
    to prevent reusing old test videos.
    """
    count = db.query(func.count(MediaFile.id)).filter(
        MediaFile.hash_sha256 == media.hash_sha256,
        MediaFile.id != media.id
    ).scalar()
    return count > 0

@celery_app.task
def process_fraud_checks(result_id: str):
    """
    Background Task to score a test result for potential fraud.
    It runs immediately after file upload triggers it.
    """
    db = SessionLocal()
    try:
        result = db.query(TestResult).filter(TestResult.id == result_id).first()
        if not result:
            logger.error(f"TestResult {result_id} not found.")
            return

        total_risk_score = 0.0
        fraud_flags = []
        
        # 1. Geo-Fencing Drift
        # Strict logic: anything above 10 meters gets penalized, rejecting if > 50 was done at API layer.
        drift = result.deviation_meters
        if drift > 10.0:
            risk = min((drift - 10) * 2, 40.0) # Cap at 40
            total_risk_score += risk
            fraud_flags.append({
                "type": "geo_drift",
                "risk_score": risk,
                "details": f"Test performed {drift:.1f}m away from specific target."
            })

        # 2. Duplicate Media & AI YOLO checks
        media_files = db.query(MediaFile).filter(MediaFile.result_id == result.id).all()
        for media in media_files:
            # Check Hash duplicates
            is_dup = check_duplicate_video(media, db)
            if is_dup:
                risk = 80.0
                total_risk_score += risk
                fraud_flags.append({
                    "type": "duplicate_media",
                    "risk_score": risk,
                    "details": "This video/image hash was uploaded in a previous test. Highly suspicious."
                })
            
            # Run AI Stub
            ai_data = detect_equipment_in_media(media.id, db)
            if not ai_data["equipment_found"]:
                risk = 60.0
                total_risk_score += risk
                fraud_flags.append({
                    "type": "missing_equipment",
                    "risk_score": risk,
                    "details": f"AI could not detect heavy construction equipment. Confidence: {1-ai_data['confidence']:.2f}"
                })
        
        # Decide if flagged or verified based on thresholds
        # Scale risk out of 100
        total_risk_score = min(total_risk_score, 100.0)
        
        if total_risk_score >= 60.0:
            from app.models.base import AIVerificationStatus
            result.ai_verification_status = AIVerificationStatus.flagged
            logger.warning(f"Result {result_id} flagged with risk score {total_risk_score}")
        else:
            from app.models.base import AIVerificationStatus
            result.ai_verification_status = AIVerificationStatus.verified
            
        # Insert flags into DB
        for flag in fraud_flags:
            db_flag = FraudFlag(
                result_id=result.id,
                flag_type=flag["type"],
                risk_score=flag["risk_score"],
                details={"message": flag["details"]}
            )
            db.add(db_flag)
            
        # Aggregate logic towards Engineer risk
        engineer = result.assignment.engineer
        # simple moving average
        engineer.fraud_risk_score = (engineer.fraud_risk_score * 0.9) + (total_risk_score * 0.1)
        
        db.commit()

    except Exception as e:
        logger.error(f"Error processing fraud checks: {e}")
        db.rollback()
    finally:
        db.close()
