import os

import boto3
from botocore.config import Config
from dotenv import load_dotenv
load_dotenv()

endpoint_url = os.getenv("AWS_ENDPOINT_URL") or None

client_kwargs = {
    "region_name": os.getenv("AWS_REGION") or "us-east-1",
    "aws_access_key_id": os.getenv("AWS_ACCESS_KEY_ID") or None,
    "aws_secret_access_key": os.getenv("AWS_SECRET_KEY") or None,
}

if endpoint_url:
    client_kwargs["endpoint_url"] = endpoint_url
    client_kwargs["config"] = Config(
        signature_version="s3v4",
        s3={"addressing_style": "path"},
    )

s3 = boto3.client("s3", **client_kwargs)