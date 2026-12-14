#!/usr/bin/env python3
"""Record a CEO decision given in chat. The ONLY sanctioned way to write approvals/approved/.

Usage:
  python3 ops/record_approval.py --id A-20261214-niche --gate niche \
      --decision approved --quote "yes go with niche 3" [--allows tool1,tool2] [--target X] [--expires YYYY-MM-DD]

Only the Product Owner (the main session talking to the CEO) may run this, and only with the CEO's
exact words from chat. Rejections are written to approvals/rejected/.
"""
import argparse, datetime as dt, os, re, sys

ROOT = os.environ.get("CLAUDE_PROJECT_DIR") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser()
ap.add_argument("--id", required=True)
ap.add_argument("--gate", required=True, choices=["niche", "idea", "script", "packaging", "publish", "spend", "other"])
ap.add_argument("--decision", required=True, choices=["approved", "rejected"])
ap.add_argument("--quote", required=True, help="the CEO's exact words from chat")
ap.add_argument("--summary", default="")
ap.add_argument("--allows", default="")
ap.add_argument("--target", default="")
ap.add_argument("--expires", default="")
a = ap.parse_args()
if not re.fullmatch(r"[A-Za-z0-9._-]+", a.id):
    sys.exit("bad id")
if len(a.quote.strip()) < 2:
    sys.exit("the CEO's words are required")
folder = "approved" if a.decision == "approved" else "rejected"
path = os.path.join(ROOT, "approvals", folder, a.id + ".md")
os.makedirs(os.path.dirname(path), exist_ok=True)
if os.path.exists(path):
    sys.exit(f"{path} already exists")
now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
allows = ", ".join(x.strip() for x in a.allows.split(",") if x.strip())
lines = ["---", f"id: {a.id}", f"gate: {a.gate}", f"decision: {a.decision}",
         f"approved_by: {'CEO' if a.decision == 'approved' else 'none'}", f"decided_at: {now}",
         "channel: chat", f"allows: [{allows}]"]
if a.target: lines.append(f'target: "{a.target}"')
if a.expires: lines.append(f"expires: {a.expires}")
lines += ["---", "", f"# {a.summary or a.id}", "", "CEO's words (verbatim):", "", f"> {a.quote}", ""]
open(path, "w", encoding="utf-8").write("\n".join(lines))
print(os.path.relpath(path, ROOT))
