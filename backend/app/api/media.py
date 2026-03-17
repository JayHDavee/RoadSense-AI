import hashlib
import uuid
import re
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from datetime import datetime

from app.api import deps
from app.models.base import TestResult, MediaFile, MediaType, User
from app.schemas.media import MediaFileResponse
from app.services import storage
from app.services.fraud_scorer import process_fraud_checks

router = APIRouter()

def get_hash(file_bytes: bytes) -> str:
    return hashlib.sha256(file_bytes).hexdigest()

@router.post("/upload", response_model=MediaFileResponse)
async def upload_media(
    result_id: str = Form(...),
    media_type: MediaType = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_active_engineer)
):
    """
    Upload a media file (image/video) as proof for a test result.
    It generates a SHA256 Hash of the file to prevent manipulation.
    """
    result = db.query(TestResult).filter(TestResult.id == result_id).first()
    if not result:
        raise HTTPException(status_code=404, detail="Test Result not found")
        
    # Check ownership
    if current_user.engineers[0].id != result.assignment.engineer_id:
        raise HTTPException(status_code=403, detail="Not authorized")

    contents = await file.read()
    file_hash = get_hash(contents)
    
    # Reset file to start for uploading to S3
    await file.seek(0)
    
    ext = file.filename.split(".")[-1]
    object_key = f"media/{result_id}/{uuid.uuid4()}.{ext}"
    
    # Upload to S3/MinIO
    try:
        storage.upload_file_obj(file.file, object_key, content_type=file.content_type)
    except Exception as e:
        raise HTTPException(status_code=500, detail="Failed to upload file to storage")

    # Create Database record
    media_file = MediaFile(
        result_id=result.id,
        s3_key=object_key,
        media_type=media_type,
        hash_sha256=file_hash,
        timestamp_embed=datetime.utcnow() 
        # In a real scenario we could extract EXIF gps_embed and timestamp_embed
    )
    
    # Update Result's simple signature hash to bundle proof mathematically
    # Combines assignment id + hash of media
    result.signature_hash = hashlib.sha256(f"{result.assignment_id}_{file_hash}".encode()).hexdigest()


    db.add(media_file)
    db.commit()
    db.refresh(media_file)
    
    # Trigger AI checks in the background securely via Redis message broker
    process_fraud_checks.delay(str(result.id))
    
    return media_file
