import boto3
from botocore.exceptions import ClientError
from app.core.config import settings

s3_client = boto3.client(
    's3',
    endpoint_url=settings.S3_ENDPOINT_URL,
    aws_access_key_id=settings.S3_ACCESS_KEY,
    aws_secret_access_key=settings.S3_SECRET_KEY,
    region_name=settings.S3_REGION
)

def ensure_bucket_exists():
    """Ensure the target bucket exists in MinIO/S3."""
    try:
        s3_client.head_bucket(Bucket=settings.S3_BUCKET_NAME)
    except ClientError as e:
        error_code = e.response['Error']['Code']
        if error_code == '404':
            s3_client.create_bucket(Bucket=settings.S3_BUCKET_NAME)
        else:
            raise

def upload_file_obj(file_obj, object_name: str, content_type: str = None) -> str:
    """Upload a file to an S3 bucket and return the Object Key."""
    ensure_bucket_exists()
    
    extra_args = {}
    if content_type:
        extra_args['ContentType'] = content_type
        
    try:
        s3_client.upload_fileobj(
            file_obj,
            settings.S3_BUCKET_NAME,
            object_name,
            ExtraArgs=extra_args
        )
        return object_name
    except ClientError as e:
        import logging
        logging.error(f"S3 Upload failed: {e}")
        raise e

def generate_presigned_url(object_name: str, expiration=3600) -> str:
    """Generate a presigned URL to share an S3 object"""
    try:
        response = s3_client.generate_presigned_url('get_object',
                                                    Params={'Bucket': settings.S3_BUCKET_NAME,
                                                            'Key': object_name},
                                                    ExpiresIn=expiration)
    except ClientError as e:
        return None
    return response
