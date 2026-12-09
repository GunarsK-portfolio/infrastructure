#!/bin/bash
# Create the S3 bucket files-api uses

set -euo pipefail

echo "Initializing S3..."

awslocal s3 mb s3://portfolio-files

echo "S3 initialization complete"
