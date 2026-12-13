# Architecture

    Browser (React + Vite + Tailwind)
      └─ API Gateway (HTTP API)
           └─ Lambda (Python 3.13)
                ├─ S3: PDFs (private; upload by presigned URL)
                ├─ pypdf: text per page
                ├─ Bedrock Converse: structured extraction
                ├─ Pydantic + evidence check: reject dates not backed by the text
                ├─ DynamoDB: notices, deadlines, profiles
                └─ EventBridge Scheduler → reminder Lambda → SNS email

## Decisions
- pypdf instead of Textract. Scanned/image-only PDFs are not supported.
- Date comparison and collisions are plain Python, never the model.
- Every deadline needs a source sentence. Phase 2 also checks that the sentence occurs in the PDF text
  and that its date matches. "Verified" means the student confirmed it.
- One Lambda handler serves both local development and the cloud.
- The model ID is an environment variable.

## Permissions and cost risks (check before deploying)
- Bedrock: not an Always Free service; usage draws on credits. Nova 2 Lite is reachable from
  ap-south-1 only through the *global* inference profile, so requests can be processed outside India.
  Its model card lists no structured-output support on bedrock-runtime, so we validate JSON ourselves.
- IAM needs: bedrock:InvokeModel (inference profile and model), s3:GetObject/PutObject,
  dynamodb item actions, scheduler:CreateSchedule/DeleteSchedule, iam:PassRole for the scheduler
  role, sns:Publish/Subscribe. Workshop accounts may block some of these.
- SNS email: each recipient must click a confirmation link. A topic sends to all subscribers,
  so per-student reminders need subscription filter policies. Do this before using real users.
- API Gateway and S3 allowances depend on account age and plan; treat them as credit-funded.
- Public API without auth: before deploying, set throttling and a file size limit, and add a budget alert.
- Textract: avoid; appears unavailable on the Free Plan.
- Not used: NAT Gateway, Aurora, OpenSearch, EC2, SageMaker.

## Folder structure (now)
    backend/
      local_server.py
      src/noticeradar/{app,config,models}.py
      tests/
    frontend/src/{components,pages,lib}
    docs/

## Added in later phases
    backend/src/noticeradar/{pdf,extract,collisions,storage,reminders}.py
    infra/template.yaml        (AWS SAM, Phase 3)
