"""Offline agent: search -> collect facts -> check rules -> answer with a source."""
import re
from .eligibility import QUESTIONS, check
from .profile import parse
from .retriever import BY_ID, SCHEMES, Retriever

FALLBACK = ("Iska pakka jawab mere documents mein nahi hai, isliye main andaza nahi lagaunga. "
            "Kripya https://www.myscheme.gov.in par dekhein ya apne nazdeeki CSC kendra se poochein.")
ELIG = r"eligible|patra|paatra|mil(?:e|ega|egi|\s*sakt)|le sakt|apply|kar sakt|khol sakt|योग्य|पात्र|मिलेग|मिल सक|(?:umar|age|उम्र)\D{0,12}\d|\d+\s*(?:saal|साल)"
ALL = r"(?:kaun\s*si|kaunsi|konsi|which|कौन सी|कौनसी).*(?:yojana|yojna|scheme|योजना)"

# Topics that share words with our schemes but are not covered. Better to say "I don't know" than answer about the wrong scheme.
OUT_OF_SCOPE = r"crop|fasal|फसल|car insurance|bike insurance|home loan|awas|mudra|personal loan|education loan|epf ka|pan card|ration card|scholarship"

class Agent:
    def __init__(self):
        self.retriever, self.profile, self.scheme, self.pending = Retriever(), {}, None, None

    def ask(self, message):
        """Returns {answer, action, scheme_id, status, sources}."""
        was_pending = self.pending
        facts = parse(message, was_pending)
        self.profile.update(facts)
        if re.search(ALL, message.lower()):
            self.pending = self.scheme = None
            return self._match_all()
        hits = [] if re.search(OUT_OF_SCOPE, message.lower()) else self.retriever.search(message)
        if was_pending and was_pending in facts:
            return self._check(self.scheme)
        if not hits:
            if was_pending: return self._reply(QUESTIONS[was_pending], "ask", self.scheme, "need_info")
            if self.scheme and facts: return self._check(self.scheme)
            return self._reply(FALLBACK, "fallback")
        self.pending, self.scheme = None, hits[0][1]["id"]
        if re.search(ELIG, message.lower()): return self._check(self.scheme)
        s = BY_ID[self.scheme]
        rules = "\n".join(f"- {r['why']}" for r in s["rules"])
        return self._reply(f"{s['name']}: {s['benefit_hi']}.\n\nMukhya shartein:\n{rules}\n{s['note']}".strip(), "info", s["id"])

    def _reply(self, text, action, sid=None, status=None):
        src = [BY_ID[sid]["source"]] if sid else []
        if src and action != "ask": text += f"\n\nSource: {src[0]} (checked {BY_ID[sid]['checked_on']})"
        return dict(answer=text, action=action, scheme_id=sid, status=status, sources=src)

    def _check(self, sid):
        res, s = check(sid, self.profile), BY_ID[sid]
        self.pending = None
        if res["status"] == "need_info":
            self.pending = res["missing"][0]
            return self._reply(QUESTIONS[self.pending], "ask", sid, "need_info")
        if res["status"] == "eligible":
            text = f"Aap {s['name']} ki mukhya shartein poori karte hain.\nFayda: {s['benefit_hi']}.\n{s['note']}\nAntim faisla vibhag karega."
        else:
            text = f"Aapki di hui jaankari ke hisaab se aap {s['name']} ke liye patra nahi lagte.\nWajah: {'; '.join(res['failed'])}.\n{s['note']}"
        return self._reply(text.replace("\n\n", "\n"), "decision", sid, res["status"])

    def _match_all(self):
        if not self.profile:
            return self._reply("Apni umar aur thodi jaankari batayein, jaise: 'meri umar 65 hai aur parivar BPL mein hai'.", "ask")
        res = [check(s["id"], self.profile) for s in SCHEMES]
        yes = [BY_ID[r["scheme_id"]] for r in res if r["status"] == "eligible"]
        maybe = [BY_ID[r["scheme_id"]]["name"] for r in res if r["status"] == "need_info"]
        text = "\n".join(f"- {s['name']}: {s['benefit_hi']}. {s['source']}" for s in yes) or "- Abhi kisi yojana ki sabhi shartein confirm nahi hui"
        if maybe: text += "\n\nAur jaankari chahiye: " + ", ".join(maybe)
        state = self.profile.get("state")
        if state and not any(s["state"] == state for s in SCHEMES):
            text += f"\n\n{state} ki apni yojanayein abhi mere paas nahi hain. https://www.myscheme.gov.in par dekhein."
        out = self._reply("Aapki jaankari ke hisaab se:\n" + text, "list")
        out.update(sources=[s["source"] for s in yes], matches=[s["id"] for s in yes])
        return out
