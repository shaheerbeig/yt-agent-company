# Studio Hub dashboard

- Live page: https://claude.ai/artifact/XTfFkJYrr3inASocgEz1i4 (artifact slug `f6ab12a5-a297-434e-9777-63b308fd4e25`, private to the CEO)
- Rebuild: `python3 ops/hub/build.py` -> `ops/hub/dist/index.html`
- Republish (PO, after every job): publish_files with that slug, the latest base_version, files `[{as: index.html, path: ops/hub/dist/index.html}]`
- Data: `agents.json` (roster, gates, milestones), `decisions.json` (what waits on the CEO; status `ready` turns the header red),
  `events.jsonl` (every agent appends `{"ts","agent","status":"running|done|waiting|blocked","msg"}`),
  `ops/ledger/*.jsonl` (credit spend), `research/niches/*-niche-longlist.json`.
