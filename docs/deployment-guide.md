# Deployment guide

This guide describes a manual deployment of the demo in AWS. It creates billable resources. Use a test account, review current AWS pricing, and remove resources when finished.

## Prerequisites

- An AWS account and a user authorized to create the listed resources.
- AWS Region `ap-south-1` selected for S3, Lambda, and DynamoDB.
- A globally unique S3 bucket name. The assignment name `raw-data-ingestion-2026` may already be taken.
- A local Python environment for optional validation. The Lambda runtime supplies `boto3`; install `requirements.txt` only if you want to run the module locally.

## 1. Create the DynamoDB table

1. Create a table named `FileProcessingMetadata`.
2. Set partition key to `file_name`, type **String**, with no sort key.
3. Use on-demand capacity for a small demonstration.
4. Leave the table empty until a CSV is uploaded.

## 2. Create the Lambda execution role

1. Create an IAM role trusted by `lambda.amazonaws.com`.
2. Attach the permissions in [lambda-execution-policy.json](../infrastructure/lambda-execution-policy.json), replacing every `ACCOUNT_ID` with your AWS account ID.
3. If the role needs to create its own log group, keep `logs:CreateLogGroup`; otherwise create the group beforehand and scope the logging permissions to it.
4. Name the role `AssignmentLambdaExecutionRole` or update the Lambda setup and user policy to match.

The execution role is for the function. Do not put long-lived AWS credentials in Lambda environment variables or source code.

## 3. Create and configure the Lambda function

1. Create `CSVFileProcessor` in `ap-south-1` using a supported Python runtime.
2. Select the execution role above.
3. Upload `src/lambda_function.py` as the function code, with handler `lambda_function.lambda_handler`.
4. Set environment variable `TABLE_NAME` to `FileProcessingMetadata`.
5. For a small demo, start with 128 MB memory and a 30-second timeout; adjust after measuring your own files.

## 4. Create the S3 bucket and trigger

1. Create a private bucket in `ap-south-1`; enable all S3 Block Public Access settings and default server-side encryption.
2. Add an S3 event notification for **All object create events**, suffix `.csv`, targeting `CSVFileProcessor`.
3. Allow the S3 console workflow to add the Lambda invoke permission. The resulting resource policy should restrict the source to your bucket and account, as shown in [lambda-resource-policy.json](../infrastructure/lambda-resource-policy.json).
4. Do not configure this function to write processed objects back into the same triggering prefix. That could create a recursive invocation loop.

## 5. Upload and verify

1. Upload `datasets/sample_inventory.csv` to the bucket.
2. Open the Lambda CloudWatch log group `/aws/lambda/CSVFileProcessor`; find the `Processed File Metrics:` line.
3. In DynamoDB, scan `FileProcessingMetadata` and confirm that `file_name`, `file_type`, `file_size_bytes`, `rows`, `columns`, and `processed_at` are present.
4. Check Lambda metrics for invocation count, duration, and errors.
5. Upload the second sample under a different key and verify the second item.

## IAM policy notes

[iam-user-policy.json](../infrastructure/iam-user-policy.json) is a sanitized copy of the assignment policy. Replace `ACCOUNT_ID` before use and review every action/resource for your deployment. It includes console discovery and troubleshooting permissions beyond the Lambda runtime permissions. The Lambda resource policy is normally added by the S3 trigger setup; do not attach it as an identity policy.

For a real account, enable MFA for human identities, avoid root credentials for routine work, and prefer temporary credentials or IAM Identity Center where appropriate. These example policies are not a substitute for a current least-privilege review.

## Clean up

Disable or delete the S3 notification, delete the Lambda function, remove the IAM role and assignment policies when no longer needed, empty and delete the S3 bucket, and delete the DynamoDB table. Check CloudWatch log retention and any remaining charges.
