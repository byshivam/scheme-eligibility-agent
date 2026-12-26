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
