# Deploy (AWS CloudShell, region Sydney)

Creates: one Lambda, one HTTP API, one DynamoDB table (on demand), one private S3 bucket, one IAM role,
and SAM's own artifact bucket. All bill per use; at demo traffic the expected cost is very small.
First set a budget alert: Billing and Cost Management → Budgets → Create budget.

    git clone -b phase-2 https://github.com/SiddhidhChChandra/Notice-Radar.git
    cd Notice-Radar
    bash scripts/deploy.sh

The `Url` printed at the end is the app. Enter the access code when asked.
When Bedrock access works:  `EXTRACTOR=bedrock bash scripts/deploy.sh`
Logs:  `sam logs --stack-name noticeradar --region ap-southeast-2`

## Remove after the 16th
Empty the bucket (S3 console), then:  `sam delete --stack-name noticeradar --region ap-southeast-2`

## Limits
One shared code, not user accounts: everyone with it sees and can delete the same notices.
The PDF link carries the code in its address. Do not upload private documents. No reminders yet.
