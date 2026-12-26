"""Run the LLM agent in 11 Indian languages and write reports/languages.md.

Works with any OpenAI-compatible server (OPENAI_BASE_URL, OPENAI_API_KEY, OPENAI_MODEL).
Checks are automatic: right rule result, no invented numbers or links, reply in the right script.
They do not measure how natural the language is.
"""
import csv, datetime, json, os, pathlib, re, sys, time, unicodedata
ROOT = pathlib.Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))
from agent.llm import LLMAgent

def script_share(text, script):
    letters = [c for c in re.sub(r"https?://\S+", "", text) if c.isalpha()]
    return sum(unicodedata.name(c, "").startswith(script) for c in letters) / len(letters) if letters else 0

def score(out, case, script):
    checks = [t["result"] for t in out["trace"] if t["tool"] == "check_eligibility"]
    last = checks[-1] if checks else {}
    return {"decision": last.get("scheme_id") == case["scheme"] and last.get("status") == case["status"],
            "grounded": bool(out["grounded"]), "language": script_share(out["answer"], script) >= .6}

def run(data, make_agent):
    rows = []
    for lang, item in data["languages"].items():
        for cid, case in data["cases"].items():
            start = time.time()
            try:
                out = make_agent().ask(item[cid]); marks = score(out, case, item["script"]); answer = out["answer"]
            except Exception as e:  # one bad reply must not lose the whole report
                marks, answer = dict(decision=False, grounded=False, language=False), f"ERROR {type(e).__name__}: {e}"
            rows.append(dict(language_name=lang, case=cid, seconds=round(time.time() - start), answer=answer, **marks))
            print(lang, cid, marks, rows[-1]["seconds"], "s", flush=True)
    return rows

def report(rows, model, when):
    tick = lambda v: "yes" if v else "NO"
    passed = sum(r["decision"] and r["grounded"] and r["language"] for r in rows)
    out = ["# Language report", "", f"Model: `{model}` | Run: {when} UTC | **All three checks passed: {passed}/{len(rows)}**", "",
           "- **Decision:** the model picked the right scheme and passed the right facts, so the coded rules gave the expected result",
           "- **Grounded:** no number or link outside the tool results. If not, the reply was replaced by the fallback",
           "- **Language:** at least 60% of letters are in the expected script (Hindi and Marathi share one, so this cannot tell them apart)", "",
           "These checks do not judge how natural or accurate the wording is. The questions have not been reviewed by native speakers.", "",
           "| Language | Case | Decision | Grounded | Language | Seconds |", "|---|---|---|---|---|---|"]
    out += [f"| {r['language_name']} | {r['case']} | {tick(r['decision'])} | {tick(r['grounded'])} | {tick(r['language'])} | {r['seconds']} |" for r in rows]
    out += ["", "## Replies"]
    for r in rows: out += ["", f"**{r['language_name']}, {r['case']}**", "", *("> " + l for l in r["answer"].splitlines())]
    return "\n".join(out) + "\n", passed

if __name__ == "__main__":
    data = json.loads(pathlib.Path(__file__).with_name("languages.json").read_text(encoding="utf-8"))
    options = {"temperature": 0, "seed": 1}
    if os.environ.get("REASONING_EFFORT"): options["reasoning_effort"] = os.environ["REASONING_EFFORT"]
    rows = run(data, lambda: LLMAgent(options=options))
    when = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M")
    text, passed = report(rows, os.environ["OPENAI_MODEL"], when)
    folder = ROOT / "reports"; folder.mkdir(exist_ok=True)
    (folder / "languages.md").write_text(text, encoding="utf-8")
    history = folder / "history.csv"; new = not history.exists()
    with history.open("a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new: w.writerow(["run_utc", "model", "passed", "total", "decision", "grounded", "language"])
        w.writerow([when, os.environ["OPENAI_MODEL"], passed, len(rows), *(sum(r[k] for r in rows) for k in ("decision", "grounded", "language"))])
    # Low scores are reported, not hidden. Fail only if nothing worked, which means a broken setup.
    sys.exit(all(r["answer"].startswith("ERROR") for r in rows))
