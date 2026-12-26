# Scheme Eligibility Agent

![tests and evals](https://github.com/byshivam/scheme-eligibility-agent/actions/workflows/ci.yml/badge.svg)

A small agent that helps people in India check whether they may qualify for a government scheme. It understands Hindi, Hinglish and English, asks for missing facts one at a time, and replies in Hinglish with an official source (LLM mode replies in the user's language).

## Why
A wrong "yes" costs someone a day's wages and a trip to an office. So the language model never decides eligibility: plain rules do, and when the documents have no answer the agent says so.

## How it works
1. **Search:** BM25 over 18 scheme documents (`agent/retriever.py`)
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

## Sample chat (offline mode, real output)
```
You: ladki bahin ke liye eligible hoon kya
Agent: Aap kis rajya mein rehte hain?
You: Maharashtra
Agent: Kya aavedak mahila hain? (haan/nahi)
You: haan
Agent: Aapki umar kitni hai?
You: 30
Agent: Parivar ki saalana aay kitni hai? (rupaye mein, jaise 2 lakh)
You: 2 lakh
Agent: Kya aapka bank ya post office account hai? (haan/nahi)
You: haan
Agent: Aap Mukhyamantri Majhi Ladki Bahin (Maharashtra) ki mukhya shartein poori karte hain.
Fayda: Maharashtra ki patra mahilaon ko ₹1,500 mahina.
Avivahit mahila parivar se ek hi ho sakti hai. Naye aavedan khule hain ya nahi, portal par dekhein.
Antim faisla vibhag karega.

Source: https://ladakibahin.maharashtra.gov.in/yojna (checked 2026-12-26)
```

## Languages
- **Offline mode:** understands Hindi, Hinglish and English, replies in Hinglish.
- **LLM mode:** told to reply in any Indian language the user writes in. The number check reads Indian digits too (₹६,००० = ₹6,000). Wording still needs review by native speakers.
- **Weekly report:** GitHub Actions runs the agent in 11 languages every Monday with a small open model (Gemma 4 E2B through Ollama, no API key) and saves the scores and full replies in `reports/languages.md`.

## Coverage
**Central (14):** PM-KISAN, PMJJBY, PMSBY, Atal Pension, Sukanya Samriddhi, Ayushman Vay Vandana (70+), old age, widow and disability pensions (NSAP), Ujjwala, PM-SYM, PM Vishwakarma, PMMVY, PM SVANidhi

**State (4):** Majhi Ladki Bahin (Maharashtra), Ladli Behna (Madhya Pradesh), Subhadra (Odisha), Kanya Sumangala (Uttar Pradesh)

The official [myScheme](https://www.myscheme.gov.in) portal lists over 5,000 schemes. This project does not try to copy it. A scheme is added only after its main rules are read from an official source, and everything else is sent to myScheme.

To add one: edit `data/build_schemes.py`, add any new question to `agent/eligibility.py`, add test cases, run the evals.

## Evaluation (offline mode)
| Set | First run | After fixes |
|---|---|---|
| Development, 52 cases | 49 | 52 |
| Second set, 28 cases written after the first fixes | 24 | 28 |
| Third set, 28 cases for the 8 schemes added later | 26 | 28 |

The first-run scores on the second and third sets are the fairer numbers. All sets have now been used for fixes, so 100% does not mean the agent is perfect. One of the three first-run failures on the development set was a mistake in the test case.

Failures that changed the design:
- "Crop insurance" was answered with accident insurance. Topics that share words with a covered scheme now go to the fallback.
- "हाँ" was not read as yes, because the regex word boundary breaks after Hindi vowel signs.
- Adding "Ladki Bahin" broke an older question about opening an account for a "ladki" (girl). The older evals caught it.
- "PAN card" matched the Ayushman card.

## Limits
- 18 schemes out of thousands, with 4 states. Rules cover the main conditions, not every exclusion.
- One person per chat.
- The LLM loop is tested with a fake client. Live scores come from a small open model on two questions per language; larger models have not been scored.
- The number check catches invented figures, not every wrong sentence.
- Not tested with real users. Scheme facts were checked on 2026-12-26 and can change. The department makes the final decision.
