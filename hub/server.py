#!/usr/bin/env python3
"""Studio Hub: live local control room for the agent company.

  python3 hub/server.py            -> http://localhost:8765

Streams ops/hub/events.jsonl live (Server-Sent Events) as agents work: every command they run,
page they open, video frame they grab and document they write. Python standard library only.
"""
import json, mimetypes, os, posixpath, sys, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVENTS = os.path.join(ROOT, "ops", "hub", "events.jsonl")
SHOTS = os.path.join(ROOT, "ops", "hub", "shots")
DOC_DIRS = ["research", "docs", "knowledge-base/playbooks", "ops/tasks", "scripts", "approvals", "lessons"]
DOC_EXT = (".md", ".json", ".txt")
PORT = int(os.environ.get("HUB_PORT", sys.argv[1] if len(sys.argv) > 1 else 8765))


def read_json(rel, default):
    try:
        return json.load(open(os.path.join(ROOT, rel), encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return default


def niche_list():
    """Every scanned niche (02-scores.json), merged with its deep-dive result from niches.db where one exists."""
    scan = read_json(os.path.join("research", "niche", "02-scores.json"), [])
    status = read_json(os.path.join("research", "niche", "03-drill-status.json"), {})
    deep = {}
    try:
        sys.path.insert(0, os.path.join(ROOT, "pipeline"))
        import nichedb
        deep = {r["id"]: r for r in nichedb.all_niches()}
    except Exception:
        pass
    out = []
    for r in scan:
        d = deep.get(r["id"], {})
        out.append({"id": r["id"], "name": r["name"], "category": r.get("category"), "scan": r.get("score"),
                    "data_ok": r.get("data_ok"), "drill": status.get(r["id"]), "potential": d.get("potential"),
                    "verdict": d.get("verdict"), "best_subniche": d.get("best_subniche"), "best_angle": d.get("best_angle"),
                    "best_format": d.get("best_format"), "search": d.get("search_score"),
                    "engagement": d.get("engagement_score"), "competition": d.get("competition_score"),
                    "summary": d.get("summary"), "top_risk": d.get("top_risk"), "n_topics": d.get("n_topics"),
                    "dossier": f"research/niche/dossiers/{r['id']}.md" if d else None,
                    "small_breakouts": r.get("small_breakouts"), "outlier_rate": r.get("outlier_rate"),
                    "top3_share": r.get("top3_share")})
    return out


def events_from(offset=0):
    try:
        with open(EVENTS, "rb") as f:
            f.seek(offset)
            data = f.read()
    except OSError:
        return [], offset
    out = []
    end = data.rfind(b"\n") + 1  # only whole lines
    for line in data[:end].splitlines():
        try:
            e = json.loads(line)
        except json.JSONDecodeError:
            continue
        if e.get("shot") and not os.path.isfile(os.path.join(SHOTS, os.path.basename(str(e["shot"])))):
            e.pop("shot")  # picture taken on another machine; not here
        out.append(e)
    return out, offset + end


def docs():
    items = []
    for d in DOC_DIRS:
        base = os.path.join(ROOT, d)
        for dp, _, files in os.walk(base):
            if "/cache" in dp or "/mentor-kb" in dp:
                continue
            for fn in files:
                if fn.endswith(DOC_EXT) and not fn.startswith("."):
                    p = os.path.join(dp, fn)
                    items.append({"path": os.path.relpath(p, ROOT).replace(os.sep, "/"), "mtime": os.path.getmtime(p), "size": os.path.getsize(p)})
    return sorted(items, key=lambda x: -x["mtime"])[:60]


def budget():
    cfg = read_json("ops/budget.json", {})
    month = time.strftime("%Y-%m", time.gmtime())
    used = {}
    try:
        for line in open(os.path.join(ROOT, "ops", "ledger", f"usage-{month}.jsonl"), encoding="utf-8"):
            try:
                r = json.loads(line); used[r.get("service")] = used.get(r.get("service"), 0) + float(r.get("cost", 0))
            except json.JSONDecodeError:
                pass
    except OSError:
        pass
    return [{"name": k, "used": round(used.get(k, 0), 1), "cap": v.get("monthly_cap", 0)} for k, v in cfg.get("services", {}).items()]


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, code, body, ctype="application/json"):
        b = body if isinstance(body, bytes) else body.encode()
        try:
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(b)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(b)
        except (ConnectionError, OSError):
            pass  # browser closed or refreshed mid-request: nothing to do

    def do_GET(self):
        u = urlparse(self.path)
        q = parse_qs(u.query)
        if u.path in ("/", "/index.html"):
            return self.send(200, open(os.path.join(ROOT, "hub", "index.html"), "rb").read(), "text/html; charset=utf-8")
        if u.path == "/api/state":
            evs, off = events_from(0)
            state = {"agents": read_json("ops/hub/agents.json", {}), "decisions": read_json("ops/hub/decisions.json", {}),
                     "events": evs[-800:], "offset": off, "docs": docs(), "budget": budget()}
            state["niches"] = niche_list()
            return self.send(200, json.dumps(state, ensure_ascii=False))
        if u.path == "/api/factory":
            try:
                sys.path.insert(0, ROOT)
                from factory import core as fcore
                con = fcore.connect()
                st = fcore.status(con)
                con.close()
                st["by_stage"] = {}
                for r in st.pop("by"):
                    d = st["by_stage"].setdefault(r["stage"], {})
                    d[r["status"]] = d.get(r["status"], 0) + r["n"]
                return self.send(200, json.dumps(st, default=str))
            except Exception as e:  # factory not set up yet
                return self.send(200, json.dumps({"error": str(e)}))
        if u.path == "/api/docs":
            return self.send(200, json.dumps({"docs": docs(), "budget": budget(), "decisions": read_json("ops/hub/decisions.json", {})}))
        if u.path == "/api/doc":
            rel = posixpath.normpath(q.get("path", [""])[0].replace("\\", "/")).lstrip("/")
            full = os.path.join(ROOT, *rel.split("/"))
            ok = rel.endswith(DOC_EXT) and any(rel.startswith(d + "/") or rel == d for d in DOC_DIRS) and ".." not in rel
            if not ok or not os.path.isfile(full):
                return self.send(404, '{"error":"not found"}')
            return self.send(200, open(full, "rb").read()[:400000], "text/plain; charset=utf-8")
        if u.path.startswith("/shots/"):
            name = os.path.basename(u.path)
            full = os.path.join(SHOTS, name)
            if not os.path.isfile(full):
                return self.send(404, b"", "text/plain")
            return self.send(200, open(full, "rb").read(), mimetypes.guess_type(name)[0] or "application/octet-stream")
        if u.path == "/stream":
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Connection", "keep-alive")
            self.end_headers()
            off = int(q.get("from", ["0"])[0] or 0)
            last_ping = time.time()
            try:
                while True:
                    evs, off2 = events_from(off)
                    if off2 < off:  # file was rewritten
                        evs, off2 = events_from(0)
                    off = off2
                    for e in evs:
                        self.wfile.write(f"data: {json.dumps(e, ensure_ascii=False)}\n\n".encode())
                    if evs:
                        self.wfile.write(f"event: offset\ndata: {off}\n\n".encode())
                    if time.time() - last_ping > 15:
                        self.wfile.write(b": ping\n\n"); last_ping = time.time()
                    self.wfile.flush()
                    time.sleep(0.5)
            except (ConnectionError, OSError):
                return
        self.send(404, '{"error":"not found"}')


class Server(ThreadingHTTPServer):
    def handle_error(self, request, client_address):
        if isinstance(sys.exc_info()[1], (ConnectionError, OSError)):
            return  # Windows reports closed browser tabs as errors; ignore them
        super().handle_error(request, client_address)


if __name__ == "__main__":
    srv = Server(("127.0.0.1", PORT), H)
    srv.daemon_threads = True
    print(f"Studio Hub live at http://localhost:{PORT}  (Ctrl+C to stop)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
