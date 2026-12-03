"""Process S3 CSV uploads and store file-level metadata in DynamoDB."""

import csv
import datetime
import io
import json
import os
from urllib.parse import unquote_plus

import boto3


s3_client = boto3.client("s3")
metadata_table = boto3.resource("dynamodb").Table(
    os.environ.get("TABLE_NAME", "FileProcessingMetadata")
)


def _process_record(record):
    bucket_name = record["s3"]["bucket"]["name"]
    file_key = unquote_plus(record["s3"]["object"]["key"])
    file_size = record["s3"]["object"]["size"]
    file_extension = os.path.splitext(file_key)[1].lower()

    if file_extension != ".csv":
        raise ValueError(f"Unsupported file type: {file_extension or '(none)'}")

    response = s3_client.get_object(Bucket=bucket_name, Key=file_key)
    content = response["Body"].read().decode("utf-8-sig")
    rows = list(csv.reader(io.StringIO(content)))
    row_count = max(len(rows) - 1, 0)
    column_count = len(rows[0]) if rows else 0
    processed_at = datetime.datetime.now(datetime.timezone.utc).isoformat()

    metrics = {
        "file_name": file_key,
        "file_type": file_extension,
        "file_size_bytes": file_size,
        "rows": row_count,
        "columns": column_count,
        "processed_at": processed_at,
    }

    print("Processed File Metrics:", json.dumps(metrics))
    metadata_table.put_item(Item=metrics)
    return metrics


def lambda_handler(event, context):
    """Handle one or more S3 object-created records."""
    records = event.get("Records", [])
    if not records:
        raise ValueError("The event contains no S3 records")

    results = [_process_record(record) for record in records]
    response_body = results[0] if len(results) == 1 else results
    return {"statusCode": 200, "body": json.dumps(response_body)}
