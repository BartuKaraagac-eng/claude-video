#!/usr/bin/env python3
"""One chat completion via the Experiential Labs gateway (OpenAI-compatible). Stdlib only.

Usage: python3 tools/explabs_chat.py <model-id> "your prompt"
Key: EXPLABS_API_KEY from the environment, or from the project's .env file.
"""
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

BASE_URL = "https://api.experientiallabs.ai/v1"
ENV_FILE = Path(__file__).resolve().parent.parent / ".env"


def load_key() -> str:
    key = os.environ.get("EXPLABS_API_KEY", "").strip()
    if not key and ENV_FILE.exists():
        for line in ENV_FILE.read_text().splitlines():
            if line.startswith("EXPLABS_API_KEY="):
                key = line.split("=", 1)[1].strip().strip("\"'")
    if not key:
        sys.exit("EXPLABS_API_KEY is not set (environment or .env).")
    return key


def chat(model: str, prompt: str) -> dict:
    body = json.dumps({"model": model, "messages": [{"role": "user", "content": prompt}]}).encode()
    req = urllib.request.Request(
        f"{BASE_URL}/chat/completions",
        data=body,
        headers={"Authorization": f"Bearer {load_key()}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        sys.exit(f"HTTP {e.code}: {e.read()[:500].decode(errors='replace')}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit('usage: explabs_chat.py <model-id> "prompt"')
    result = chat(sys.argv[1], sys.argv[2])
    print(result["choices"][0]["message"]["content"])
    print("usage:", json.dumps(result.get("usage", {})))
