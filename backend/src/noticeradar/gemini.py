"""Google Gemini extractor. Same prompt and same evidence checks as the Bedrock one."""
import json
import os
import urllib.request
from datetime import date

from .bedrock import PROMPT, checked
from .models import Category, Notice

URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"


def ask(system: str, text: str) -> str:
    model = os.getenv("GEMINI_MODEL", "gemini-flash-latest")
    body = {"systemInstruction": {"parts": [{"text": system}]},
            "contents": [{"role": "user", "parts": [{"text": text}]}],
            "generationConfig": {"temperature": 0, "responseMimeType": "application/json"}}
    request = urllib.request.Request(
        URL.format(model=model), data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"]})
    with urllib.request.urlopen(request, timeout=40) as response:
        parts = json.load(response)["candidates"][0]["content"]["parts"]
    return "".join(p.get("text", "") for p in parts if not p.get("thought"))


def extract_with_gemini(pages: list[str], filename: str, today: date) -> tuple[Notice, list[str]]:
    text = "\n\n".join(f"--- page {i} ---\n{p}" for i, p in enumerate(pages, 1))[:60_000]
    reply = ask(PROMPT.format(today=today, categories=[c.value for c in Category]), text)
    return checked(reply, pages, filename, today)
