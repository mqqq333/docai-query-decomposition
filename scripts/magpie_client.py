"""Minimal client for the local Magpie router (OpenAI Responses API at 127.0.0.1:3425).

Reads the bearer token and actor header from ~/.codex/config.toml at call time; never prints or stores them.
Usage (smoke test): python magpie_client.py MODEL "prompt"
"""
import json
import os
import re
import sys
import tomllib
import urllib.request

BASE = "http://127.0.0.1:3425/v1"


def _headers():
    cfg = tomllib.load(open(os.path.expanduser("~/.codex/config.toml"), "rb"))
    prov = cfg["model_providers"]["magpie"]
    tok = str(prov.get("experimental_bearer_token", ""))
    if not re.fullmatch(r"[!-~]+", tok):              # printable ASCII, no whitespace / newlines
        raise RuntimeError("magpie: bearer token missing or malformed in ~/.codex/config.toml (value not shown)")
    h = {k: str(v) for k, v in prov.get("http_headers", {}).items() if k.lower() != "authorization"}
    h["Content-Type"] = "application/json"
    h["Authorization"] = "Bearer " + tok                   # validated token wins over any configured header
    return h


def ask(model, prompt, temperature=None, timeout=300):
    body = {"model": model, "input": prompt}
    if temperature is not None:
        body["temperature"] = temperature
    try:
        req = urllib.request.Request(BASE + "/responses", json.dumps(body).encode(), _headers())
        with urllib.request.urlopen(req, timeout=timeout) as r:
            out = json.load(r)
        texts = [c.get("text", "") for item in out.get("output", []) if item.get("type") == "message"
                 for c in item.get("content", [])]
        result = "".join(texts), out.get("model"), out.get("usage")
    except Exception as e:  # never surface the original exception: its text or chain can contain request headers
        code = getattr(e, "code", None)
        raise RuntimeError(f"magpie request failed: {type(e).__name__}" + (f" HTTP {code}" if code else "")) from None
    return result


if __name__ == "__main__":
    text, model, usage = ask(sys.argv[1], sys.argv[2])
    print("served model:", model, "| usage:", usage)
    print(text)
