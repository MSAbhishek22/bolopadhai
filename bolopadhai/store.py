"""Tiny JSONL history store — stdlib only. No PII beyond what the
user typed; history lives in data/history.jsonl (git-ignored)."""
import json
import os
import threading

_lock = threading.Lock()


def _path(data_dir):
    return os.path.join(data_dir, "history.jsonl")


def append(data_dir, entry):
    os.makedirs(data_dir, exist_ok=True)
    with _lock, open(_path(data_dir), "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def recent(data_dir, limit=20):
    p = _path(data_dir)
    if not os.path.exists(p):
        return []
    with open(p, encoding="utf-8") as f:
        lines = [json.loads(x) for x in f if x.strip()]
    return lines[-limit:]
