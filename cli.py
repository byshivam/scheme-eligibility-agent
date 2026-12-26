import argparse
p = argparse.ArgumentParser(description="Scheme Eligibility Agent")
p.add_argument("--llm", action="store_true", help="use an LLM (needs OPENAI_API_KEY and OPENAI_MODEL)")
if p.parse_args().llm:
    from agent.llm import LLMAgent as A
else:
    from agent.core import Agent as A
bot = A()
print("Yojana ke baare mein poochein. Band karne ke liye 'exit'.")
while True:
    try: q = input("\nYou: ").strip()
    except (EOFError, KeyboardInterrupt): break
    if q.lower() in {"exit", "quit"}: break
    if q: print("\nAgent:", bot.ask(q)["answer"])
