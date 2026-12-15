"""Unit tests for the niche deep-dive glue (no network). Run: python evals/niche/test_niche.py"""
import os, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ["FACTORY_DB"] = os.path.join(tempfile.mkdtemp(), "f.db")
os.environ["NICHE_DB"] = os.path.join(tempfile.mkdtemp(), "n.db")
sys.path.insert(0, os.path.join(ROOT, "pipeline"))
import niche, nichedb  # noqa: E402

ok = fail = 0
def t(name, cond):
    global ok, fail
    ok, fail = (ok + 1, fail) if cond else (ok, fail + 1)
    print(("PASS " if cond else "FAIL ") + name)

N = {"id": "x", "seed_queries": ["ponzi scheme documentary"], "drill_stems": ["ponzi scheme"]}
ac = {"ponzi scheme|": {"suggestions": ["ponzi scheme explained", "ponzi scheme board game", "ponzi scheme explained in hindi",
                                        "ponzi scheme song", "ponzi scheme madoff"]},
      "ponzi scheme a|": {"suggestions": ["ponzi scheme explained simply", "ponzi scheme अर्थ", "ponzi scheme allen stanford"]}}
subs = niche.pick_subqueries(N, ac)
t("keeps real sub-niches", "ponzi scheme madoff" in subs and "ponzi scheme allen stanford" in subs)
t("drops games, songs, non-English", not any(x in " | ".join(subs) for x in ("board game", "hindi", "song", "अर्थ")))
t("drops near-duplicates", not ("ponzi scheme explained" in subs and "ponzi scheme explained simply" in subs))
t("expansions cover A-Z and prefixes", len(niche.expansions("abc")) == 1 + 26 + len(niche.PREFIXES) + len(niche.SUFFIXES))
t("subs from About page text", niche.subs_of("https://y/c", {}, {"https://y/c": {"subs_text": "10.5K"}}) == 10500)
t("subs from channel job first", niche.subs_of("https://y/c/", {"https://y/c": {"subs": 7}}, {}) == 7)
bad = nichedb.check({"id": "x", "name": "n", "verdict": "great", "potential": 140, "summary": "", "must_haves": {},
                     "subniches": [], "angles": [], "formats": [], "topics": [], "risks": [], "best": {}})
t("dossier check catches problems", len(bad) >= 6)
good = {"id": "x", "name": "n", "verdict": "maybe", "potential": 60, "summary": "s",
        "must_haves": {k: {"score": 50, "evidence": "e"} for k in ("search", "engagement", "competition")},
        "subniches": [{"name": str(i)} for i in range(5)], "angles": [{"angle": str(i)} for i in range(5)],
        "formats": [{"format": "f"}], "topics": [{"title": str(i)} for i in range(30)],
        "risks": [{"risk": "r", "severity": "fatal"}], "best": {"subniche": "a", "angle": "b", "format": "c"}}
t("good dossier passes", nichedb.check(good) == [])
nichedb.store(good, 55, "finance", "d.md"); nichedb.store(good, 55, "finance", "d.md")
rows = nichedb.all_niches()
t("store is idempotent", len(rows) == 1 and rows[0]["n_topics"] == 30 and rows[0]["top_risk"] == "r")
print(f"\n{ok}/{ok + fail} passed")
sys.exit(1 if fail else 0)
