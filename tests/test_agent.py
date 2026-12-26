import json
from types import SimpleNamespace as NS
import pytest
from agent.core import Agent
from agent.eligibility import QUESTIONS, check
from agent.llm import FALLBACK, LLMAgent, grounded
from agent.profile import parse
from agent.retriever import SCHEMES

@pytest.mark.parametrize("sid,age,extra,want", [
    ("pmjjby",17,{},"not_eligible"),("pmjjby",18,{},"eligible"),("pmjjby",50,{},"eligible"),("pmjjby",51,{},"not_eligible"),
    ("pmsby",70,{},"eligible"),("pmsby",71,{},"not_eligible"),
    ("apy",39,{"pays_income_tax":False},"eligible"),("apy",40,{"pays_income_tax":False},"not_eligible"),
    ("pmjay-70",69,{},"not_eligible"),("pmjay-70",70,{},"eligible"),
    ("ignoaps",59,{"bpl":True},"not_eligible"),("ignoaps",60,{"bpl":True},"eligible")])
def test_age_boundaries(sid, age, extra, want):
    assert check(sid, {"age": age, "bank_account": True, **extra})["status"] == want

def test_every_rule_has_a_question_and_source():
    for s in SCHEMES:
        assert s["source"].startswith("https://") and ".gov.in" in s["source"]
        assert all(r["field"] in QUESTIONS for r in s["rules"])

def test_missing_facts_never_become_a_decision():
    assert all(check(s["id"], {})["status"] == "need_info" for s in SCHEMES)

def test_parser_negation_and_child_age():
    assert parse("bank account nahi hai")["bank_account"] is False
    assert parse("beti 9 saal ki hai") == {"daughter_age": 9}
    assert "owns_farm_land" not in parse("kya kheti ki zameen chahiye")

def test_match_all():
    a = Agent(); a.ask("meri umar 72 hai aur parivar bpl mein hai")
    assert set(a.ask("mere liye kaunsi yojana hai")["matches"]) == {"pmjay-70", "ignoaps"}

def test_grounding_rejects_invented_numbers_and_links():
    ev = "₹6,000 https://www.pmkisan.gov.in/"
    assert grounded("₹6000 https://www.pmkisan.gov.in/", ev)
    assert not grounded("₹8,000 milega", ev)
    assert not grounded("dekhein https://fake.example/", ev)

def fake_client(*replies):
    it = iter(replies)
    return NS(chat=NS(completions=NS(create=lambda **k: NS(choices=[NS(message=next(it))]))))
def call(name, args): return NS(content=None, tool_calls=[NS(id="1", function=NS(name=name, arguments=json.dumps(args)))])

def test_llm_loop_blocks_ungrounded_answer():
    c = fake_client(call("search_schemes", {"query": "pm kisan"}), NS(content="Aapko ₹9,999 milenge", tool_calls=None))
    out = LLMAgent(c, "fake").ask("pm kisan mein kitna milta hai")
    assert out["answer"] == FALLBACK and not out["grounded"]

def test_llm_loop_passes_grounded_answer_and_survives_bad_tool_call():
    c = fake_client(call("nope", {}), call("search_schemes", {"query": "pm kisan"}), NS(content="Saal mein ₹6,000 milte hain", tool_calls=None))
    out = LLMAgent(c, "fake").ask("pm kisan mein kitna milta hai")
    assert out["grounded"] and "6,000" in out["answer"]

def test_money_and_state_parsing():
    assert parse("2.5 lakh", "family_income")["family_income"] == 250000
    assert parse("12 hazaar", "monthly_income")["monthly_income"] == 12000
    assert parse("UP", "state")["state"] == parse("main UP se hoon")["state"] == "Uttar Pradesh"
    assert "state" not in parse("sign up kaise karein")

@pytest.mark.parametrize("income,want", [(250000, "eligible"), (250001, "not_eligible")])
def test_state_scheme_income_limit(income, want):
    p = dict(state="Maharashtra", woman=True, age=30, bank_account=True)
    assert check("mh-ladki-bahin", {**p, "family_income": income})["status"] == want
    assert check("mh-ladki-bahin", {**p, "state": "Goa", "family_income": income})["status"] == "not_eligible"

def test_uncovered_state_is_admitted():
    a = Agent(); a.ask("meri umar 72 hai, main Bihar mein rehta hoon")
    assert "Bihar ki apni yojanayein abhi mere paas nahi" in a.ask("mere liye kaunsi yojana hai")["answer"]

@pytest.mark.parametrize("answer", ["वर्षाला ₹६,०००", "বছরে ₹৬,০০০", "ஆண்டுக்கு ₹௬,௦௦௦", "ਸਾਲ ਵਿੱਚ ₹੬,੦੦੦"])
def test_grounding_reads_indian_digits(answer):
    assert grounded(answer, "₹6,000") and not grounded(answer, "₹8,000")

def test_language_scoring_and_report():
    import pathlib, sys
    sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "evals"))
    from run_languages import report, run, script_share
    assert script_share("আপনি যোগ্য https://x.gov.in", "BENGALI") == 1 and script_share("hello", "TAMIL") == 0
    data = {"cases": {"c": {"scheme": "pmjjby", "status": "not_eligible"}}, "languages": {"Hindi": {"script": "DEVANAGARI", "c": "उम्र 55"}}}
    good = lambda: LLMAgent(fake_client(call("check_eligibility", {"scheme_id": "pmjjby", "profile": {"age": 55}}), NS(content="आप पात्र नहीं हैं", tool_calls=None)), "fake")
    assert report(run(data, good), "fake", "now")[1] == 1
    broken = lambda: LLMAgent(fake_client(), "fake")
    rows = run(data, broken)
    assert rows[0]["answer"].startswith("ERROR") and report(rows, "fake", "now")[1] == 0

def test_tool_syntax_never_reaches_the_user():
    leak = NS(content='search_schemes{query:<|"|>Atal<|"|>}<tool_call|>', tool_calls=None)
    assert LLMAgent(fake_client(*[leak] * 5), "fake").ask("Atal pension?")["answer"] == FALLBACK
    assert LLMAgent(fake_client(leak, NS(content="Aapki umar kitni hai?", tool_calls=None)), "fake").ask("Atal pension?")["answer"] == "Aapki umar kitni hai?"
