"""One tiny Bedrock call to prove your credentials and model access work."""
import os

import boto3

region = os.getenv("AWS_REGION", "ap-south-1")
model = os.getenv("BEDROCK_MODEL_ID", "global.amazon.nova-2-lite-v1:0")
try:
    reply = boto3.client("bedrock-runtime", region_name=region).converse(
        modelId=model, messages=[{"role": "user", "content": [{"text": "Reply with the word OK"}]}],
        inferenceConfig={"maxTokens": 20})
    print("SUCCESS:", "".join(b.get("text", "") for b in reply["output"]["message"]["content"]))
except Exception as exc:
    print("FAILED:", type(exc).__name__, exc)
