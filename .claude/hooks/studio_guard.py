#!/usr/bin/env python3
"""Studio guardrails, enforced by Claude Code hooks (not by asking agents nicely).

Usage (wired in .claude/settings.json):
  studio_guard.py pre    # PreToolUse : may DENY a tool call
  studio_guard.py post   # PostToolUse: logs credit usage to the ledger

Rules:
  R1 No self-approval: nothing may write into approvals/approved/ (only the
     approve-on-merge GitHub Action does that when the CEO merges a PR).
  R2 Publishing / public actions need a CEO approval file.
  R3 Paid generation (video, image, voice, music...) needs a CEO approval file.
  R4 Monthly credit caps per service (ops/budget.json), logged in ops/ledger/.

Stdlib only. Fails CLOSED for R1-R3 if config is unreadable.
"""
import datetime as dt
import glob
import json
import os
import re
import sys

ROOT = os.environ.get("CLAUDE_PROJECT_DIR") or os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", ".."))
BUDGET_FILE = os.path.join(ROOT, "ops", "budget.json")
LEDGER_DIR = os.path.join(ROOT, "ops", "ledger")
APPROVED_DIR = os.path.join(ROOT, "approvals", "approved")

WRITE_TOOLS = {"Write", "Edit", "MultiEdit", "NotebookEdit"}
# Commands that can write files. A redirect only counts when it points INTO approvals/approved
# (so read-only commands like `ls approvals/approved 2>&1` stay allowed).
BASH_WRITE_OPS = re.compile(
    r"(\bcp\b|\bmv\b|\brm\b|\btouch\b|\btee\b|\bln\b|\binstall\b|\brsync\b|"
    r"sed\s+-i|git\s+mv|git\s+rm|\bpython3?\b|\bnode\b|\bperl\b|\bdd\b|\bmkdir\b|"
    r">>?\s*['\"]?[^\s;&|]*approvals/approved)")


def deny(reason):
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason": "STUDIO GUARD: " + reason}}))
    sys.exit(0)


def month():
    return dt.date.today().strftime("%Y-%m")


def load_budget():
    with open(BUDGET_FILE) as f:
        return json.load(f)


def ledger_path():
    return os.path.join(LEDGER_DIR, f"usage-{month()}.jsonl")


def spent(service):
    total = 0.0
    try:
        with open(ledger_path()) as f:
            for line in f:
                try:
                    e = json.loads(line)
                except ValueError:
                    continue
                if e.get("service") == service:
                    total += float(e.get("cost", 0))
    except FileNotFoundError:
        pass
    return total


def service_for(tool, budget):
    for name, svc in budget.get("services", {}).items():
        if re.search(svc["match"], tool):
            return name, svc
    return None, None


def approval_for(tool, tool_input):
    """Return the approval file that allows this call, or None."""
    blob = json.dumps(tool_input, sort_keys=True)
    today = dt.date.today().isoformat()
    for path in sorted(glob.glob(os.path.join(APPROVED_DIR, "*.md"))):
        try:
            text = open(path, encoding="utf-8").read()
        except OSError:
            continue
        meta = {}
        for line in text.splitlines()[:40]:
            m = re.match(r"^([a-z_]+):\s*(.*)$", line.strip())
            if m:
                value = re.sub(r"\s+#.*$", "", m.group(2))  # drop inline YAML comments
                meta[m.group(1)] = value.strip().strip('"').strip("'")
        if meta.get("approved_by", "").upper() != "CEO":
            continue
        if meta.get("expires") and meta["expires"] < today:
            continue
        allows = [a.strip() for a in meta.get("allows", "").strip("[]").split(",") if a.strip()]
        if not any(a == tool or (a.endswith("*") and tool.startswith(a[:-1])) for a in allows):
            continue
        target = meta.get("target", "")
        if target and target not in blob:
            continue
        return os.path.relpath(path, ROOT)
    return None


def pre(event):
    tool = event.get("tool_name", "")
    ti = event.get("tool_input", {}) or {}

    # R1: no self-approval
    if tool in WRITE_TOOLS:
        p = str(ti.get("file_path") or ti.get("notebook_path") or "")
        if "approvals/approved" in p.replace("\\", "/"):
            deny("agents may not write approvals. Put the packet in approvals/pending/ "
                 "and open a PR; the CEO approves by merging it.")
    if tool == "Bash":
        cmd = str(ti.get("command", ""))
        sanctioned = re.fullmatch(r"\s*python3 ops/record_approval\.py(\s+(--[a-z]+(\s+(\"[^\"`$]*\"|'[^']*'|[^\s;&|<>`$]+))?))+\s*", cmd)
        if "record_approval.py" in cmd and not sanctioned:
            deny("run ops/record_approval.py on its own, with quoted arguments only.")
        if "approvals/approved" in cmd and BASH_WRITE_OPS.search(cmd):
            deny("shell commands may not modify approvals/approved/ (CEO-only, via PR merge).")

    try:
        budget = load_budget()
    except Exception as e:  # fail closed for paid/publish tools only
        if tool.startswith("mcp__"):
            deny(f"cannot read ops/budget.json ({e}); blocking MCP calls until fixed.")
        return

    # R2: publishing / public actions
    if re.search(budget.get("publish_tools", "$^"), tool):
        ok = approval_for(tool, ti)
        if not ok:
            deny(f"'{tool}' is a public/publishing action and needs a CEO approval file in "
                 "approvals/approved/ (approved_by: CEO, allows: [tool], target: <id>).")
        return

    # R3: paid generation
    if re.search(budget.get("approval_required_tools", "$^"), tool):
        ok = approval_for(tool, ti)
        if not ok:
            deny(f"'{tool}' spends paid generation credits and needs a CEO approval file "
                 "(rulebook rule 6: never spend paid credits without CEO approval).")

    # R4: monthly caps
    name, svc = service_for(tool, budget)
    if name and tool not in budget.get("free_tools", []):
        cost = float(svc.get("costs", {}).get(tool, svc.get("default_cost", 1)))
        cap = float(svc.get("monthly_cap", 0))
        used = spent(name)
        if used + cost > cap:
            deny(f"{name} monthly cap reached ({used:g} used + {cost:g} > cap {cap:g}). "
                 "Ask the CEO to raise ops/budget.json or wait for next month.")


def post(event):
    tool = event.get("tool_name", "")
    try:
        budget = load_budget()
    except Exception:
        return
    name, svc = service_for(tool, budget)
    if not name or tool in budget.get("free_tools", []):
        return
    cost = float(svc.get("costs", {}).get(tool, svc.get("default_cost", 1)))
    # Prefer the actual cost the service reports, when it does.
    resp = event.get("tool_response")
    text = json.dumps(resp) if not isinstance(resp, str) else resp
    for pat in (r'"used"\s*:\s*([0-9.]+)', r'"credits_charged"\s*:\s*([0-9.]+)'):
        m = re.search(pat, text or "")
        if m:
            cost = float(m.group(1))
            break
    os.makedirs(LEDGER_DIR, exist_ok=True)
    with open(ledger_path(), "a") as f:
        f.write(json.dumps({"ts": dt.datetime.now().isoformat(timespec="seconds"),
                            "service": name, "tool": tool, "cost": cost}) + "\n")


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "pre"
    try:
        event = json.load(sys.stdin)
    except ValueError:
        return
    (pre if mode == "pre" else post)(event)


if __name__ == "__main__":
    main()
