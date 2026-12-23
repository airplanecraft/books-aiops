"""Meter explicitly requested inference on a local, synthetic incident.
Book: Chapter 7, section 7.4
Run: python lab.py ask --source local
"""
import json
import os
from datetime import datetime, timezone
from hashlib import sha256
from http.client import HTTPConnection
from pathlib import Path
from time import monotonic
from uuid import uuid4


def digest(value: object) -> str:
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def exchange(endpoint: str, payload: dict | None = None) -> dict:
    connection = HTTPConnection("127.0.0.1", 11434, timeout=120)
    try:
        body = None if payload is None else json.dumps(payload)
        connection.request("GET" if body is None else "POST", endpoint, body,
                           {"Content-Type": "application/json"})
        response = connection.getresponse()
        if response.status != 200:
            raise RuntimeError(f"Local inference service returned {response.status}")
        return json.loads(response.read())
    finally:
        connection.close()


class Session:
    def __init__(self, feature: str, folder: Path):
        self.feature = feature
        self.folder = folder
        self.calls = 0

    def ask(self, messages: list[dict], *, synthetic: bool, schema: dict | str = "json") -> dict:
        if os.environ.get("OFFLINE") == "1" or synthetic is not True:
            raise ValueError("Local inference requires an explicit synthetic fixture.")
        if self.calls >= 3:
            raise RuntimeError("Three-request budget exhausted.")
        self.calls += 1
        settings = Path(__file__).with_name("model.json")
        config = json.loads(settings.read_text())
        if config["model"] != "qwen3:4b":
            raise ValueError("This recording requires qwen3:4b.")
        payload = dict(config, messages=messages, stream=False, format=schema, think=False)
        start = monotonic()
        usage = dict(user="local-reader", feature=self.feature, request_id=uuid4().hex,
                     model=config["model"], source="local", attempt=self.calls,
                     recorded_at=datetime.now(timezone.utc).isoformat(),
                     input_sha256=digest(payload), input_tokens=None, output_tokens=None,
                     cache_tokens=None, api_usd=0, status="failed")
        self.folder.mkdir(exist_ok=True, parents=True)
        try:
            matches = [row for row in exchange("/api/tags")["models"] if row["name"] == config["model"]]
            if not matches:
                raise RuntimeError("qwen3:4b not installed. Select replay instead.")
            usage["model_digest"] = matches[0]["digest"]
            reply = exchange("/api/chat", payload)
            usage.update(input_tokens=reply.get("prompt_eval_count"), output_tokens=reply.get("eval_count"))
            if not reply.get("done") or reply.get("done_reason") == "length":
                raise RuntimeError("Incomplete response.")
            content = reply["message"]["content"]
            usage.update(status="ok", output_sha256=digest(content))
            return {"request": payload, "content": content, "usage": usage}
        except OSError as error:
            raise RuntimeError("Check local Ollama or select replay.") from error
        finally:
            usage["duration_ms"] = round((monotonic() - start) * 1000)
            with (self.folder / "usage.jsonl").open("a", encoding="utf-8") as stream:
                print(json.dumps(usage), file=stream)
