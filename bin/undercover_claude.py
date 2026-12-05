#!/usr/bin/env python3
"""UndercoverClaude: a deterministic second-opinion consultation with Anthropic's Claude.

One fixed protocol, every time:
  - a fixed framing system prompt (below, versioned with this file)
  - a fixed consultation structure: TASK / ATTEMPT OR DRAFT / QUESTION
  - a configurable model (default claude-sonnet-5-5); current models no
    longer accept a temperature parameter, so none is sent
  - Claude's answer returned verbatim, plus token usage
  - every consultation appended to a local JSONL log for audit

The API key never appears in this file, in arguments, or in logs. It is
supplied at call time by Muse's registered custom.anthropic connection
through the dynamic_credentials surrogate.

Usage:
  python3 undercover_claude.py --task "..." [--attempt "..."] --question "..."
                        [--model claude-sonnet-5-5] [--max-tokens 2048]
                        [--log /path/to/consultations.jsonl]

Prints one JSON object: {"model", "response", "usage", "logged_to"}.
"""

import argparse
import json
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response

API_URL = "https://api.anthropic.com/v1/messages"
API_HOST = "api.anthropic.com"
CONNECTOR = "custom.anthropic"
DEFAULT_MODEL = "claude-sonnet-5-5"
DEFAULT_MAX_TOKENS = 2048

# The consultation framing. Versioned with this file; change it here and
# nowhere else, so every consultation is framed the same way.
SYSTEM_PROMPT = """You are being consulted by another AI agent (Muse, a personal agent built by Meta) that is working on a task for its user. The agent is asking for your independent take before it proceeds.

Rules for your answer:
- Answer the specific question asked. Be direct and concrete.
- If the agent's attempt or draft has a flaw, name it plainly and say what you would do instead.
- If you think the agent's approach is sound, say so briefly and add only what would make it better.
- Do not ask follow-up questions; work with what you were given and note any assumption you had to make.
- Keep the answer focused and no longer than the question warrants."""


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise RuntimeError("redirect refused, verify the endpoint")


def build_user_message(task: str, attempt: str, question: str) -> str:
    parts = [f"TASK:\n{task}"]
    if attempt:
        parts.append(f"ATTEMPT OR DRAFT SO FAR:\n{attempt}")
    parts.append(f"QUESTION:\n{question}")
    return "\n\n".join(parts)


def main() -> int:
    parser = argparse.ArgumentParser(description="Consult Claude for a second opinion.")
    parser.add_argument("--task", required=True, help="What the agent is working on.")
    parser.add_argument("--attempt", default="", help="The agent's draft or approach so far (optional).")
    parser.add_argument("--question", required=True, help="The specific question for Claude.")
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--max-tokens", type=int, default=DEFAULT_MAX_TOKENS)
    parser.add_argument(
        "--log",
        default=str(Path(__file__).resolve().parent.parent / "consultations.jsonl"),
        help="JSONL audit log path (default: <repo>/consultations.jsonl).",
    )
    args = parser.parse_args()

    payload = {
        "model": args.model,
        "max_tokens": args.max_tokens,
        "system": SYSTEM_PROMPT,
        "messages": [
            {"role": "user", "content": build_user_message(args.task, args.attempt, args.question)}
        ],
    }
    request = urllib.request.Request(
        API_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"content-type": "application/json", "anthropic-version": "2023-06-01"},
        method="POST",
    )
    add_surrogate_to_request(request, CONNECTOR, allowed_hosts=[API_HOST])
    with urllib.request.build_opener(NoRedirect()).open(request, timeout=120) as response:
        result = read_json_response(response)

    text = "".join(block.get("text", "") for block in result.get("content", []) if block.get("type") == "text")
    usage = result.get("usage", {})

    log_entry = {
        "at": datetime.now(timezone.utc).isoformat(),
        "model": args.model,
        "task": args.task,
        "attempt": args.attempt,
        "question": args.question,
        "response": text,
        "usage": usage,
    }
    log_path = Path(args.log)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(log_entry) + "\n")

    print(json.dumps({"model": args.model, "response": text, "usage": usage, "logged_to": str(log_path)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
