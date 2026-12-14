#!/usr/bin/env python3
"""Tests for .claude/hooks/studio_guard.py. Run: python3 evals/hooks/test_studio_guard.py

Each test builds a throw-away project folder, feeds the hook a tool-call event
and checks whether it was denied.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import datetime as dt

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
HOOK = os.path.join(REPO, ".claude", "hooks", "studio_guard.py")


def project(approvals=None, ledger=None):
    d = tempfile.mkdtemp(prefix="studio-test-")
    os.makedirs(os.path.join(d, "ops"))
    shutil.copy(os.path.join(REPO, "ops", "budget.json"), os.path.join(d, "ops", "budget.json"))
    os.makedirs(os.path.join(d, "approvals", "approved"))
    for name, text in (approvals or {}).items():
        open(os.path.join(d, "approvals", "approved", name), "w").write(text)
    if ledger:
        os.makedirs(os.path.join(d, "ops", "ledger"))
        p = os.path.join(d, "ops", "ledger", f"usage-{dt.date.today():%Y-%m}.jsonl")
        open(p, "w").write("".join(json.dumps(e) + "\n" for e in ledger))
    return d


def run(proj, mode, event):
    env = dict(os.environ, CLAUDE_PROJECT_DIR=proj)
    r = subprocess.run([sys.executable, HOOK, mode], input=json.dumps(event),
                       capture_output=True, text=True, env=env)
    return r.stdout


def denied(out):
    return '"permissionDecision": "deny"' in out


APPROVAL = """---
approved_by: CEO
allows: [mcp__vidIQ__vidiq_video_upload]
target: vid-001
expires: 2999-01-01
---
Approved by merge of PR #1
"""

CASES = []


def case(fn):
    CASES.append(fn)
    return fn


@case
def write_to_approved_is_denied():
    p = project()
    return denied(run(p, "pre", {"tool_name": "Write",
                                 "tool_input": {"file_path": f"{p}/approvals/approved/x.md"}}))


@case
def write_to_pending_is_allowed():
    p = project()
    return not denied(run(p, "pre", {"tool_name": "Write",
                                     "tool_input": {"file_path": f"{p}/approvals/pending/x.md"}}))


@case
def bash_copy_into_approved_is_denied():
    p = project()
    return denied(run(p, "pre", {"tool_name": "Bash",
                                 "tool_input": {"command": "cp a.md approvals/approved/a.md"}}))


@case
def bash_read_approved_is_allowed():
    p = project()
    return not denied(run(p, "pre", {"tool_name": "Bash",
                                     "tool_input": {"command": "ls approvals/approved"}}))


@case
def bash_read_with_stderr_redirect_is_allowed():
    p = project()
    return not denied(run(p, "pre", {"tool_name": "Bash",
                                     "tool_input": {"command": "ls -la approvals/approved/ 2>&1 && git status"}}))


@case
def bash_redirect_into_approved_is_denied():
    p = project()
    return denied(run(p, "pre", {"tool_name": "Bash",
                                 "tool_input": {"command": "printf 'approved_by: CEO' > approvals/approved/x.md"}}))


@case
def publish_without_approval_is_denied():
    p = project()
    return denied(run(p, "pre", {"tool_name": "mcp__vidIQ__vidiq_video_upload",
                                 "tool_input": {"title": "x", "file": "vid-001.mp4"}}))


@case
def publish_with_matching_approval_is_allowed():
    p = project({"pub.md": APPROVAL})
    return not denied(run(p, "pre", {"tool_name": "mcp__vidIQ__vidiq_video_upload",
                                     "tool_input": {"file": "vid-001.mp4"}}))


@case
def approval_for_other_video_does_not_count():
    p = project({"pub.md": APPROVAL})
    return denied(run(p, "pre", {"tool_name": "mcp__vidIQ__vidiq_video_upload",
                                 "tool_input": {"file": "vid-999.mp4"}}))


@case
def expired_approval_does_not_count():
    p = project({"pub.md": APPROVAL.replace("2999-01-01", "2000-01-01")})
    return denied(run(p, "pre", {"tool_name": "mcp__vidIQ__vidiq_video_upload",
                                 "tool_input": {"file": "vid-001.mp4"}}))


@case
def approval_not_signed_by_ceo_does_not_count():
    p = project({"pub.md": APPROVAL.replace("approved_by: CEO", "approved_by: product-owner")})
    return denied(run(p, "pre", {"tool_name": "mcp__vidIQ__vidiq_video_upload",
                                 "tool_input": {"file": "vid-001.mp4"}}))


@case
def paid_generation_without_approval_is_denied():
    p = project()
    return denied(run(p, "pre", {"tool_name": "mcp__vidIQ__vidiq_generate_video",
                                 "tool_input": {"prompt": "x"}}))


@case
def research_call_under_cap_is_allowed():
    p = project()
    return not denied(run(p, "pre", {"tool_name": "mcp__vidIQ__vidiq_outliers",
                                     "tool_input": {"query": "psychology"}}))


@case
def research_call_over_cap_is_denied():
    p = project(ledger=[{"service": "vidiq", "tool": "x", "cost": 120}])
    return denied(run(p, "pre", {"tool_name": "mcp__vidIQ__vidiq_outliers",
                                 "tool_input": {"query": "psychology"}}))


@case
def free_tool_ignores_cap():
    p = project(ledger=[{"service": "vidiq", "tool": "x", "cost": 999}])
    return not denied(run(p, "pre", {"tool_name": "mcp__vidIQ__vidiq_balance", "tool_input": {}}))


@case
def exa_agent_capped_at_zero():
    p = project()
    return denied(run(p, "pre", {"tool_name": "mcp__Exa__agent_run", "tool_input": {"query": "x"}}))


@case
def post_logs_actual_cost():
    p = project()
    run(p, "post", {"tool_name": "mcp__tubealfred__youtube_channel_get", "tool_input": {},
                    "tool_response": {"billing": {"credits_charged": 3}}})
    led = open(os.path.join(p, "ops", "ledger", f"usage-{dt.date.today():%Y-%m}.jsonl")).read()
    return '"cost": 3.0' in led and '"service": "tubealfred"' in led


@case
def broken_budget_blocks_mcp_but_not_files():
    p = project()
    open(os.path.join(p, "ops", "budget.json"), "w").write("{broken")
    a = denied(run(p, "pre", {"tool_name": "mcp__vidIQ__vidiq_outliers", "tool_input": {}}))
    b = not denied(run(p, "pre", {"tool_name": "Write", "tool_input": {"file_path": f"{p}/x.md"}}))
    return a and b


@case
def stamped_template_with_inline_comments_is_read():
    """The real approvals/TEMPLATE.md, as the approve-on-merge workflow stamps it."""
    here = os.path.dirname(os.path.abspath(__file__))
    tpl = open(os.path.join(here, "..", "..", "approvals", "TEMPLATE.md"), encoding="utf-8").read()
    tpl = tpl.replace("approved_by: PENDING", "approved_by: CEO")
    tpl = tpl.replace("allows: []", "allows: [mcp__vidIQ__vidiq_generate_thumbnail]")
    tpl = tpl.replace("expires: YYYY-MM-DD", "expires: 2099-01-01")
    p = project({"thumb.md": tpl})
    ok = not denied(run(p, "pre", {"tool_name": "mcp__vidIQ__vidiq_generate_thumbnail", "tool_input": {}}))
    other = denied(run(p, "pre", {"tool_name": "mcp__vidIQ__vidiq_generate_video", "tool_input": {}}))
    return ok and other


@case
def chat_approval_recorder_is_allowed():
    p = project()
    cmd = 'python3 ops/record_approval.py --id A-1 --gate niche --decision approved --quote "yes go with 3"'
    return not denied(run(p, "pre", {"tool_name": "Bash", "tool_input": {"command": cmd}}))


@case
def chained_recorder_command_is_denied():
    p = project()
    cmd = 'python3 ops/record_approval.py --id A-1 --gate niche --decision approved --quote "ok"; rm -rf ops'
    return denied(run(p, "pre", {"tool_name": "Bash", "tool_input": {"command": cmd}}))


if __name__ == "__main__":
    failed = 0
    for fn in CASES:
        ok = fn()
        failed += not ok
        print(("PASS " if ok else "FAIL ") + fn.__name__)
    print(f"\n{len(CASES) - failed}/{len(CASES)} passed")
    sys.exit(1 if failed else 0)
