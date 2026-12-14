#!/usr/bin/env python3
"""Build the Studio Hub dashboard (ops/hub/dist/index.html) from the repo's live files.

Reads: ops/hub/agents.json, ops/hub/decisions.json, ops/hub/events.jsonl,
       ops/budget.json + ops/ledger/usage-YYYY-MM.jsonl, research/niches/*-niche-longlist.json (latest)
Then the Product Owner publishes dist/index.html to the Studio Hub artifact.
"""
import datetime as dt, glob, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P = lambda *a: os.path.join(ROOT, *a)


def jsonl(path):
    out = []
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            line = line.strip()
            if line:
                try:
                    out.append(json.loads(line))
                except json.JSONDecodeError:
                    pass
    return out


def main():
    roster = json.load(open(P("ops/hub/agents.json"), encoding="utf-8"))
    decisions = json.load(open(P("ops/hub/decisions.json"), encoding="utf-8"))
    events = [e for e in jsonl(P("ops/hub/events.jsonl")) if e.get("ts") and e.get("agent")]
    for e in events:  # normalise timestamps without a zone to UTC
        if not e["ts"].endswith("Z") and "+" not in e["ts"][10:]:
            e["ts"] += "Z"

    month = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m")
    ledger = jsonl(P(f"ops/ledger/usage-{month}.jsonl"))
    budget_cfg = json.load(open(P("ops/budget.json"), encoding="utf-8"))
    budget = []
    for name, svc in budget_cfg.get("services", {}).items():
        used = sum(float(r.get("cost", 0)) for r in ledger if r.get("service") == name)
        budget.append({"name": name, "used": round(used, 1), "cap": svc.get("monthly_cap", svc.get("cap", 0))})

    niche_files = sorted(glob.glob(P("research/niches/*-niche-longlist.json")))
    niches, niche_file = [], ""
    if niche_files:
        try:
            niches = json.load(open(niche_files[-1], encoding="utf-8"))
            niche_file = os.path.relpath(niche_files[-1], ROOT)
        except (json.JSONDecodeError, OSError):
            niches = []

    data = {
        "generated": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "agents": roster["agents"], "gates": roster["gates"], "current_gate": roster.get("current_gate", 0),
        "milestones": roster["milestones"], "decisions": decisions, "events": events,
        "budget": budget, "niches": niches, "niche_file": niche_file,
    }
    blob = json.dumps(data, ensure_ascii=False).replace("</", "<\\/").replace("<!--", "<\\!--")
    html = open(P("ops/hub/template.html"), encoding="utf-8").read().replace("/*DATA*/null", blob, 1)
    os.makedirs(P("ops/hub/dist"), exist_ok=True)
    open(P("ops/hub/dist/index.html"), "w", encoding="utf-8").write(html)
    print(f"built ops/hub/dist/index.html: {len(events)} events, {len(niches)} niches")


if __name__ == "__main__":
    main()
