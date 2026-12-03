# AWS Serverless Data Processing Pipeline

![Cloud](https://img.shields.io/badge/Cloud-AWS-orange)
![Python](https://img.shields.io/badge/Python-3.13-blue)
![Architecture](https://img.shields.io/badge/Architecture-Serverless-364152)
![Database](https://img.shields.io/badge/Database-DynamoDB-7c3aed)

A cloud-native, event-driven data pipeline that automatically processes CSV uploads, extracts file-level metadata, and stores processing results in DynamoDB with CloudWatch observability.

> **Portfolio note:** This is a sanitized presentation of an academic assignment, not a production deployment template. AWS account identifiers have been replaced with `ACCOUNT_ID`, and the sample CSV files contain synthetic data. Review every screenshot and policy before publishing or deploying.

## Architecture

![AWS serverless data processing pipeline architecture](architecture/architecture.png)

An editable companion diagram is also available at [architecture.drawio](architecture/architecture.drawio).

1. An authenticated IAM user uploads a `.csv` file to the private S3 bucket.
2. S3 emits an `ObjectCreated` event and invokes the Lambda function.
3. Lambda reads the object, counts data rows and columns, and calculates file size.
4. Lambda writes a structured processing message to CloudWatch Logs.
5. Lambda stores the file metadata in DynamoDB.

The human IAM user, Lambda execution role, and Lambda resource-based permission have separate responsibilities. The user policy authorizes setup and inspection, the execution role allows the function to read input and write output, and the resource policy lets S3 invoke only the designated function from the configured bucket.

## Repository layout

```text
aws-serverless-data-pipeline/
├── architecture/
│   ├── architecture.drawio
│   └── architecture.png
├── datasets/
│   ├── sample_inventory.csv
│   └── sample_sensor_data.csv
├── docs/
│   ├── deployment-guide.md
│   └── troubleshooting.md
├── infrastructure/
│   ├── iam-user-policy.json
│   ├── lambda-execution-policy.json
│   └── lambda-resource-policy.json
├── screenshots/
│   ├── 01_iam_user.png
│   ├── 02_iam_permissions.png
│   ├── 03_s3_datasets.png
│   ├── 04_lambda_trigger.png
│   ├── 05_cloudwatch_logs.png
│   ├── 06_execution_metrics.png
│   └── 07_dynamodb_results.png
├── src/
│   └── lambda_function.py
├── .gitignore
├── LICENSE
├── README.md
└── requirements.txt
```

## Services and configuration

| Service | Resource | Purpose |
|---|---|---|
| Amazon S3 | `raw-data-ingestion-2026` | Private CSV input bucket; `.csv` object-created trigger |
| AWS Lambda | `CSVFileProcessor` | Reads the uploaded CSV and creates file-level metrics |
| Amazon DynamoDB | `FileProcessingMetadata` | Stores metadata, keyed by `file_name` |
| Amazon CloudWatch | `/aws/lambda/CSVFileProcessor` | Captures application logs and Lambda runtime metrics |
| AWS IAM | User, execution role, resource permission | Separates human, function, and service permissions |

The assignment was deployed in `ap-south-1` (Mumbai). The Lambda configuration used Python 3.13, 128 MB memory, and a 30-second timeout. The DynamoDB table used on-demand capacity.

The handler in this portfolio folder implements the same processing flow and also decodes S3 object keys and accepts multiple records in one event. The measured values below are from the submitted assignment evidence; they are not claimed as measurements of this repository's handler.

## Observed assignment results

These are results reported and cross-checked against the assignment's CloudWatch and DynamoDB evidence; they are not results from running this repository locally.

| Uploaded file | Data rows | Columns | Size |
|---|---:|---:|---:|
| `Occupancy_Estimation.csv` | 10,129 | 19 | 931,630 bytes |
| `inventory_initial.csv` | 150 | 7 | 8,559 bytes |

Observed Lambda durations were approximately 1,048.96 ms and 493.39 ms, respectively. An earlier failed invocation is visible in the metrics capture as well as later successful runs; see [troubleshooting.md](docs/troubleshooting.md) for what to check when validating a run.

## Screenshots

The images below are redacted copies of assignment evidence. Account identifiers, console URLs, and the S3 object owner identifier have been obscured.

### IAM user and permissions

![IAM user details](screenshots/01_iam_user.png)

![IAM policy permissions](screenshots/02_iam_permissions.png)

**Security observation:** The IAM user details screenshot shows no MFA device registered at capture time. Do not treat that screenshot as proof of MFA protection or copy that setting for a real account. Enable MFA and review the current IAM security recommendations before using an IAM user.

### S3 input and Lambda trigger

![Uploaded S3 dataset](screenshots/03_s3_datasets.png)

![S3 trigger configured on Lambda](screenshots/04_lambda_trigger.png)

### Processing logs, execution metrics, and DynamoDB output

![CloudWatch processing logs](screenshots/05_cloudwatch_logs.png)

![Lambda execution metrics](screenshots/06_execution_metrics.png)

![DynamoDB metadata results](screenshots/07_dynamodb_results.png)

## Run and deploy

Follow the [deployment guide](docs/deployment-guide.md) for a manual AWS Console setup. The policy files are reference examples and contain the literal placeholder `ACCOUNT_ID`; replace it with your own account ID before use. The bucket name must also be globally unique if you deploy a new bucket.

This repository does not deploy resources automatically. Review the policies, service quotas, region, data sensitivity, and expected charges before creating AWS resources. Remove or disable resources when finished.

## Data handling and limitations

- The sample CSVs are small, synthetic examples. Do not upload course, personal, or confidential datasets to a public repository.
- The Lambda stores metadata only; it does not transform or persist the original dataset rows.
- The `file_name` partition key means a later upload using the same object key overwrites that item's metadata.
- S3 notifications are delivered at least once. Consumers should account for possible duplicate events.
- The implementation reads each CSV into memory. For larger objects, use streaming or a managed ETL service and review Lambda memory and timeout settings.
- The supplied IAM policies reflect assignment permissions, not a security-reviewed production baseline. Narrow permissions to your actual resources and remove temporary diagnostic permissions.

## License

See [LICENSE](LICENSE). Replace the copyright holder placeholder before publishing if you want your name on the license.
