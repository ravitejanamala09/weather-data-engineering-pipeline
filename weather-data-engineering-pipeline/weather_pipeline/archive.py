import os
import boto3

def upload_raw_to_s3(path, bucket=None, region=None):
    bucket = bucket or os.getenv("S3_BUCKET")
    if not bucket:
        raise ValueError("S3_BUCKET must be configured to archive raw data")
    region = region or os.getenv("AWS_DEFAULT_REGION", "ap-south-1")
    client = boto3.client("s3", region_name=region)
    key = f"weather/raw/{path.name}"
    client.upload_file(str(path), bucket, key)
    return f"s3://{bucket}/{key}"
