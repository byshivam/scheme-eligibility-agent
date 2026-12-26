"""BM25 search over the scheme documents. No embeddings, so results are easy to explain."""
import json, math, pathlib, re
from collections import Counter

SCHEMES = json.loads((pathlib.Path(__file__).parent.parent / "data/schemes.json").read_text(encoding="utf-8"))
BY_ID = {s["id"]: s for s in SCHEMES}
# Words that appear in many questions but say nothing about which scheme is meant.
STOP = set("""yojana yojna scheme pradhan mantri pm kya hai kaise kitna kitni kitne milega milta milti mein me ke ki ka ko se
liye mere meri mera main hoon hu ho saal umar sarkari sarkar chahiye chaiye batao bata kaun kaunsi the a an is for of in what who how
i my am to and or can get year per month old age aur par naam indira gandhi hain hota hoti up free muft from on paisa nahi
apply eligible card योजना प्रधानमंत्री क्या है के की का को में से लिए मेरी मेरे मेरा कितना कितनी मिलेगा मिलता कैसे इंदिरा गांधी""".split())

def tokens(text):
    return [t for t in re.findall(r"[a-z0-9]+|[\u0900-\u097F]+", text.lower()) if t not in STOP]

class Retriever:
    def __init__(self, schemes=SCHEMES, k1=1.5, b=0.5):
        self.k1, self.b, self.schemes = k1, b, schemes
        self.docs = [Counter(tokens(f"{s['name']} {s['hindi']} {s['keywords']}")) for s in schemes]
        self.lens = [sum(d.values()) for d in self.docs]
        self.avg = sum(self.lens) / len(self.lens)
        self.df = Counter(t for d in self.docs for t in d)

    def search(self, query, k=3, min_score=1.0):
        out = []
        for s, d, n in zip(self.schemes, self.docs, self.lens):
            score = 0.0
            for t in set(tokens(query)):
                if t in d:
                    idf = math.log(1 + (len(self.docs) - self.df[t] + .5) / (self.df[t] + .5))
                    score += idf * d[t] * (self.k1 + 1) / (d[t] + self.k1 * (1 - self.b + self.b * n / self.avg))
            if score >= min_score:
                out.append((round(score, 3), s))
        return sorted(out, key=lambda x: -x[0])[:k]
