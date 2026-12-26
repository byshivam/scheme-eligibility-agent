"""Offline evaluation. Exits with an error if any score is below its gate."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from agent.core import Agent
ROOT = pathlib.Path(__file__).parent
C = {}
GATES = {"retrieval": .9, "fallback": .9, "conversations": .95}
def run(path):
    C = json.loads((ROOT / path).read_text(encoding="utf-8"))
    res = {k: [] for k in C}
    for q, sid in C["retrieval"]:
        a = Agent(); h = a.retriever.search(q); got = h[0][1]["id"] if h else None
        res["retrieval"].append((q, sid, got))
    for q in C["fallback"]: res["fallback"].append((q, "fallback", Agent().ask(q)["action"]))
    for turns, sid, status in C["conversations"]:
        a = Agent()
        for t in turns: out = a.ask(t)
        res["conversations"].append((" > ".join(turns), (sid, status), (out["scheme_id"], out["status"])))
    return res
if __name__ == "__main__":
    ok = True
    for path in sys.argv[1:] or ["cases.json", "holdout.json", "expansion.json"]:
        print(path)
        for name, rows in run(path).items():
            good = sum(e == g for _, e, g in rows); ok &= good / len(rows) >= GATES[name]
            print(f"  {name}: {good}/{len(rows)}")
            for q, e, g in rows:
                if e != g: print(f"    FAIL {q!r}: expected {e}, got {g}")
    sys.exit(not ok)
