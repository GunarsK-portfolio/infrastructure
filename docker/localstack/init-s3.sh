#!/bin/bash
# Create the S3 buckets files-api uses

set -euo pipefail

echo "Initializing S3..."

for bucket in images miniatures documents character-portraits; do
  awslocal s3 mb "s3://$bucket"
done

echo "S3 initialization complete"
