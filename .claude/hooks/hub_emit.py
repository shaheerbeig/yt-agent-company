#!/usr/bin/env python3
"""Activity hook: streams every tool call an agent makes to the Studio Hub feed.

Runs on PreToolUse (status running) and PostToolUse (status done) for every tool.
Never blocks: always exits 0 with no output. Reads agent_type when Claude Code provides it
(subagents); otherwise the main session = product-owner.
"""
import json, os, sys, time

ROOT = os.environ.get("CLAUDE_PROJECT_DIR") or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
EVENTS = os.path.join(ROOT, "ops", "hub", "events.jsonl")


def short(v, n=160):
    v = " ".join(str(v).split())
    return v if len(v) <= n else v[: n - 1] + "…"


def describe(tool, ti):
    if tool == "Bash":
        return "$ " + short(ti.get("command", ""), 200)
    if tool in ("Write", "Edit", "MultiEdit", "Read", "NotebookEdit"):
        p = str(ti.get("file_path") or ti.get("notebook_path") or "")
        verb = {"Read": "Reading", "Write": "Writing", "Edit": "Editing", "MultiEdit": "Editing"}.get(tool, "Editing")
        return f"{verb} {os.path.relpath(p, ROOT) if p.startswith(ROOT) else p}"
    if tool in ("WebSearch",):
        return "Searching the web: " + short(ti.get("query", ""))
    if tool in ("WebFetch",):
        return "Opening " + short(ti.get("url", ""))
    if tool in ("Grep", "Glob"):
        return f"Looking through files for {short(ti.get('pattern', ''), 80)}"
    if tool == "Agent":
        return "Starting agent: " + short(ti.get("description", ""))
    if tool.startswith("mcp__"):
        parts = tool.split("__")
        svc, name = (parts[1], parts[-1]) if len(parts) >= 3 else (tool, "")
        arg = ti.get("query") or ti.get("keyword") or ti.get("url") or ti.get("channel") or ti.get("videoId") or ""
        return f"{svc}: {name.replace('_', ' ')}" + (f" ({short(arg, 80)})" if arg else "")
    return tool


def main():
    try:
        ev = json.load(sys.stdin)
    except Exception:
        return
    tool = ev.get("tool_name", "")
    if tool in ("TaskUpdate", "TaskCreate", "TaskList", "TaskGet", "ToolSearch") or "claude-artifacts__db_" in tool:
        return
    phase = "running" if ev.get("hook_event_name") == "PreToolUse" else "done"
    agent = ev.get("agent_type") or ev.get("subagent_type") or "product-owner"
    line = {"ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "agent": agent, "status": phase,
            "kind": "tool", "tool": tool, "msg": describe(tool, ev.get("tool_input") or {})}
    if phase == "done":
        resp = ev.get("tool_response")
        if isinstance(resp, dict) and resp.get("stderr") and not resp.get("stdout"):
            line["status"] = "error"
    try:
        os.makedirs(os.path.dirname(EVENTS), exist_ok=True)
        with open(EVENTS, "a", encoding="utf-8") as f:
            f.write(json.dumps(line, ensure_ascii=False) + "\n")
    except OSError:
        pass


if __name__ == "__main__":
    try:
        main()
    finally:
        sys.exit(0)
