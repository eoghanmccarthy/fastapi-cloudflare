from fastapi import UploadFile
import boto3
from botocore.exceptions import ClientError
import uuid
import os


class SimpleR2Client:
    def __init__(self):
        # Load environment variables in constructor
        account_id = os.getenv("CLOUDFLARE_ACCOUNT_ID")
        access_key_id = os.getenv("R2_ACCESS_KEY_ID")
        secret_access_key = os.getenv("R2_SECRET_ACCESS_KEY")
        bucket_name = os.getenv("R2_BUCKET_NAME")
        public_url = os.getenv("R2_BUCKET_PUBLIC_URL")
        endpoint_url = os.getenv("R2_S3_JURISDICTION_URL")

        if not all([account_id, access_key_id, secret_access_key, bucket_name]):
            raise ValueError("Missing R2 credentials")

        self.bucket_name = bucket_name
        self.public_url = public_url or f"https://pub-{bucket_name}.r2.dev"

        self.s3_client = boto3.client(
            's3',
            endpoint_url=endpoint_url,
            aws_access_key_id=access_key_id,
            aws_secret_access_key=secret_access_key,
            region_name='auto'
        )

    async def test_connection(self):
        """Test R2 connection by listing bucket contents"""
        try:
            # Simple test - just list objects (doesn't matter if empty)
            self.s3_client.list_objects_v2(Bucket=self.bucket_name, MaxKeys=1)
            return True
        except ClientError as e:
            raise Exception(f"R2 connection failed: {str(e)}")

    async def upload_file(self, file: UploadFile, folder: str = "posts") -> str:
        """Upload file to R2 and return public URL"""
        try:
            # Generate unique filename
            file_extension = file.filename.split('.')[-1] if '.' in file.filename else ''
            unique_filename = f"{folder}/{uuid.uuid4().hex}.{file_extension}"

            # Upload to R2
            self.s3_client.upload_fileobj(
                file.file,
                self.bucket_name,
                unique_filename,
                ExtraArgs={
                    'ContentType': file.content_type,
                    'CacheControl': 'max-age=31536000'  # 1 year cache
                }
            )

            # Return public URL
            return f"{self.public_url}/{unique_filename}"

        except ClientError as e:
            raise Exception(f"Failed to upload to R2: {str(e)}")