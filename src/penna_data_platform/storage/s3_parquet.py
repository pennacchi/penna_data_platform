"""S3-compatible parquet storage."""

from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import datetime, timezone
from io import BytesIO

import boto3

from penna_data_platform.contracts.models import DataContract


@dataclass(frozen=True)
class StoredObject:
    """Metadata for a stored parquet object."""

    bucket: str
    key: str
    uri: str


def save_dataframe_as_parquet(
    dataframe,
    contract: DataContract,
    extracted_at: datetime,
) -> StoredObject:
    """Save a dataframe as parquet into S3-compatible object storage."""

    bucket = os.getenv(
        "PENNA_STORAGE_BUCKET",
        os.getenv("MINIO_BUCKET_NAME", "penna-platform"),
    )
    key = _build_object_key(contract, extracted_at)

    buffer = BytesIO()
    dataframe.to_parquet(buffer, index=False)
    buffer.seek(0)

    client = boto3.client(
        "s3",
        endpoint_url=os.getenv("AWS_S3_ENDPOINT_URL") or None,
        region_name=os.getenv("AWS_DEFAULT_REGION", "us-east-1"),
    )
    client.put_object(
        Bucket=bucket,
        Key=key,
        Body=buffer.getvalue(),
        ContentType="application/octet-stream",
    )

    return StoredObject(bucket=bucket, key=key, uri=f"s3://{bucket}/{key}")


def _build_object_key(contract: DataContract, extracted_at: datetime) -> str:
    utc_extracted_at = extracted_at.astimezone(timezone.utc)
    partition = utc_extracted_at.strftime("%Y-%m-%dT%H-%M-%SZ")
    return (
        f"raw-files/{contract.source.connection_id}/{contract.dataset}/"
        f"extracted_at={partition}/{contract.dataset}.parquet"
    )
