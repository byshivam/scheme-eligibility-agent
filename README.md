# Scheme Eligibility Agent

A small agent that helps people in India check whether they may qualify for a government scheme. It understands Hindi, Hinglish and English, asks for missing facts one at a time, and replies in Hinglish with an official source (LLM mode replies in the user's language).

## Why
A wrong "yes" costs someone a day's wages and a trip to an office. So the language model never decides eligibility: plain rules do, and when the documents have no answer the agent says so.

## How it works
1. **Search:** BM25 over 10 scheme documents (`agent/retriever.py`)
2. **Collect facts:** asks for the first missing detail (`agent/profile.py`)
3. **Decide:** coded rules return eligible, not eligible or need info (`agent/eligibility.py`)
4. **Answer:** with source link and the date it was checked

Two modes share the same search and rules:
- **Offline** (default): no API key, fully repeatable
- **LLM** (`--llm`): the model calls the tools and writes the reply. A reply with a number or link not found in the tool results is blocked.

## Run
```
python cli.py
pip install pytest && python -m pytest -q
python evals/run.py

pip install -r requirements.txt
export OPENAI_API_KEY=... OPENAI_MODEL=...
python cli.py --llm
```

## Evaluation (offline mode)
| Set | First run | After fixes |
|---|---|---|
| Development, 52 cases | 49 | 52 |
| Second set, 28 cases written after the first fixes | 24 | 28 |

The first-run score on the second set is the fairer number. Both sets have now been used for fixes, so 100% does not mean the agent is perfect. One of the three first-run failures on the development set was a mistake in the test case.

Failures that changed the design:
- "Crop insurance" was answered with accident insurance. Topics that share words with a covered scheme now go to the fallback.
- "हाँ" was not read as yes, because the regex word boundary breaks after Hindi vowel signs.
- "PAN card" matched the Ayushman card.

## Limits
- 10 central schemes only, no state schemes. Rules cover the main conditions, not every exclusion.
- One person per chat.
- The LLM loop is tested with a fake client. It has not been scored with a live model yet.
- The number check catches invented figures, not every wrong sentence.
- Not tested with real users. Scheme facts were checked on 2026-12-26 and can change. The department makes the final decision.

Built with AI assistance (Claude).
