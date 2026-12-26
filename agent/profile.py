"""Pull facts out of Hinglish, Hindi or English messages with simple patterns (offline mode)."""
import re
NEG = r"(?:nahi|nahin|nhi|no|not|नहीं|na)"
END = r"(?=\s|$|[.,])"  # \b is unreliable after Hindi vowel signs
YES = r"^\s*(?:haan|han|ha|haa|yes|y|ji|हाँ|हां|जी)" + END
NO = r"^\s*(?:nahi|nahin|nhi|no|n|na|नहीं)" + END
NUMERIC = {"age", "daughter_age", "disability_percent"}

FLAGS = {
 "bank_account": r"(?:bank|post office)\s*(?:ka\s*)?(?:account|khata)|बैंक खाता",
 "pays_income_tax": r"income\s*tax|इनकम टैक्स",
 "owns_farm_land": r"(?:kheti|khet)\s*(?:ki|ka)?\s*(?:zameen|jameen)?|farm\s*land|खेती",
 "family_govt_job": r"sarkari\s*naukri|सरकारी नौकरी",
 "bpl": r"\bbpl\b|बीपीएल",
 "widow": r"\bvidh[wv]a\b|\bwidow\b|विधवा",
 "has_lpg": r"(?:lpg|gas)\s*(?:ka\s*)?connection|गैस कनेक्शन",
 "poor_household": r"\bgarib\b|\bgareeb\b|गरीब",
 "woman": r"\bmahila\b|\baurat\b|महिला",
}

def parse(text, pending=None):
    t, out = text.lower(), {}
    if pending in NUMERIC:
        if m := re.search(r"\d{1,3}", t): out[pending] = int(m[0])
    elif pending and re.search(YES, t): out[pending] = True
    elif pending and re.search(NO, t): out[pending] = False
    if m := re.search(r"(\d{1,3})\s*(?:%|percent|pratishat|प्रतिशत)", t): out["disability_percent"] = int(m[1])
    child = re.search(r"(?:beti|daughter|bachi|बेटी)[^.,;\d]{0,25}(\d{1,2})\s*(?:saal|sal|year|साल)", t)
    if child: out["daughter_age"] = int(child[1]); t = t.replace(child[0], " ")
    if "age" not in out and (m := re.search(r"(?:umar|umr|age|उम्र)\D{0,12}(\d{1,3})|(\d{1,3})\s*(?:saal|sal|years?|साल)\s*(?:ka|ki|ke|old|का|की)?", t)):
        out["age"] = int(m[1] or m[2])
    # Read flags clause by clause: "kya main eligible hoon, bank account hai" asks first, then states a fact.
    for clause in re.split(r"[.,;?।]", t):
        if re.search(r"\b(?:kya|kaise|kitna|kitni|kaun)\b", clause): continue
        for field, pat in FLAGS.items():
            if field not in out and (m := re.search(pat, clause)):
                after = re.split(r"\baur\b|\bpar\b", clause[m.end():])[0]
                out[field] = not re.search(rf"(?:^|\s){NEG}(?:\s|$)", after)
    if out.get("widow"): out["woman"] = True
    if out.get("bpl"): out.setdefault("poor_household", True)
    if out.get("pays_income_tax"): out["family_pays_income_tax"] = True
    return out
