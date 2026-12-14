"""Tiny helper: log an event (and optional screenshot) to the Studio Hub feed."""
import json, os, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVENTS = os.path.join(ROOT, "ops", "hub", "events.jsonl")
SHOTS = os.path.join(ROOT, "ops", "hub", "shots")


def log(agent, msg, status="running", kind="step", **extra):
    e = {"ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "agent": agent or "product-owner",
         "status": status, "kind": kind, "msg": str(msg)[:400]}
    e.update({k: v for k, v in extra.items() if v is not None})
    os.makedirs(os.path.dirname(EVENTS), exist_ok=True)
    with open(EVENTS, "a", encoding="utf-8") as f:
        f.write(json.dumps(e, ensure_ascii=False) + "\n")
    return e


def shot_path(agent, suffix="png"):
    os.makedirs(SHOTS, exist_ok=True)
    name = f"{time.strftime('%Y%m%dT%H%M%S', time.gmtime())}-{agent}-{int(time.time()*1000) % 1000:03d}.{suffix}"
    return os.path.join(SHOTS, name), name
