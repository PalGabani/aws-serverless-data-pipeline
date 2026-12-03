# Troubleshooting

## Upload does not invoke Lambda

- Confirm the S3 notification is enabled and targets the intended function in the same Region.
- Confirm the uploaded object key ends in `.csv`; the configured suffix is case-sensitive.
- Check the Lambda function's resource-based policy for `s3.amazonaws.com`, the expected bucket ARN, and source account.
- Upload a new object after configuring the notification. Adding a trigger does not process existing objects.

## Lambda reports `AccessDenied`

- For S3 reads, check that the execution role allows `s3:GetObject` on the exact bucket and object path.
- For DynamoDB writes, check `dynamodb:PutItem` on the table ARN and that `TABLE_NAME` matches the table.
- For logs, verify the role can create the log group/stream and write log events.
- Check that the function assumes the intended execution role; user permissions do not become Lambda permissions.

## No DynamoDB item appears

- Check the matching invocation in CloudWatch before assuming the write succeeded.
- Confirm the key `file_name` is the full S3 object key and is the table's String partition key.
- A repeated upload to the same object key overwrites the existing item because `file_name` is the partition key.
- S3 event delivery may be repeated. The handler writes the same key again, so duplicate notifications can update the item's timestamp.

## CSV is rejected or metrics look unexpected

- The function accepts `.csv` extensions only. S3 suffix filters should match this.
- Input is decoded as UTF-8 (with an optional UTF-8 BOM). Other encodings can fail decoding.
- The first CSV row is treated as a header; the row count excludes it. Empty input reports zero rows and zero columns.
- CSV files with quoted delimiters are parsed using Python's CSV reader.
- The function currently reads the full object into memory. Large files can exceed Lambda memory or timeout limits; use streaming or a managed data processing service for larger workloads.

## Lambda shows an error even though a later run succeeded

CloudWatch metrics aggregate invocations across the selected time range. Inspect individual log streams and timestamps, then correlate each `START`, `Processed File Metrics`, `END`, and `REPORT` record. The assignment evidence included an earlier failed invocation followed by successful processing; report the successful output separately from the historical error rather than hiding either.
