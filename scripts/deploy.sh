#!/usr/bin/env bash
# Run in AWS CloudShell from the project folder:  bash scripts/deploy.sh
set -euo pipefail
cd "$(dirname "$0")/.."
REGION="${AWS_REGION:-ap-southeast-2}"
EXTRACTOR="${EXTRACTOR:-local}"
read -rsp "Choose an access code (8+ characters): " ACCESS_CODE; echo
[[ "$ACCESS_CODE" =~ ^[A-Za-z0-9_-]{8,}$ ]] || { echo "Use 8+ letters, digits, - or _."; exit 1; }

(cd frontend && npm ci && npm run build)
rm -rf build && mkdir build
# Fetch Linux packages built for Lambda's Python, whatever this shell runs.
python3 -m pip install -q -r backend/requirements.txt -t build \
  --platform manylinux2014_x86_64 --python-version 3.13 --only-binary=:all:
cp -r backend/src/noticeradar build/
cp -r frontend/dist build/static

sam deploy --template-file infra/template.yaml --stack-name noticeradar --region "$REGION" \
  --resolve-s3 --capabilities CAPABILITY_IAM --no-confirm-changeset --no-fail-on-empty-changeset \
  --parameter-overrides "AccessCode=$ACCESS_CODE" "Extractor=$EXTRACTOR"
