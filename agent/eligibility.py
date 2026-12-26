"""Eligibility is decided by code, never by the language model."""
from .retriever import BY_ID

QUESTIONS = {
 "age": "Aapki umar kitni hai?",
 "bank_account": "Kya aapka bank ya post office account hai? (haan/nahi)",
 "pays_income_tax": "Kya aap income tax bharte hain? (haan/nahi)",
 "family_pays_income_tax": "Kya parivar mein koi income tax bharta hai? (haan/nahi)",
 "family_govt_job": "Kya parivar mein kisi ki sarkari naukri hai ya thi? (haan/nahi)",
 "owns_farm_land": "Kya aapke parivar ke naam kheti ki zameen hai? (haan/nahi)",
 "land_before_feb_2019": "Kya zameen 1 February 2019 se pehle se aapke naam par hai? (haan/nahi)",
 "daughter_age": "Beti ki umar kitni hai?",
 "bpl": "Kya aapka parivar BPL mein hai? (haan/nahi)",
 "widow": "Kya aavedak vidhwa mahila hain? (haan/nahi)",
 "disability_percent": "Certificate mein viklangta kitne pratishat hai?",
 "woman": "Kya aavedak mahila hain? (haan/nahi)",
 "poor_household": "Kya aapka parivar garib shreni mein aata hai? (haan/nahi)",
 "has_lpg": "Kya ghar mein kisi ke naam LPG connection hai? (haan/nahi)",
 "state": "Aap kis rajya mein rehte hain?",
 "unorganised_worker": "Kya aap asangathit kshetra mein kaam karte hain, jaise mazdoori, rehdi ya gharelu kaam? (haan/nahi)",
 "monthly_income": "Aapki mahine ki kamai kitni hai? (rupaye mein)",
 "epfo_esic_nps": "Kya aap EPFO, ESIC ya NPS ke member hain? (haan/nahi)",
 "traditional_artisan": "Kya aap badhai, lohar, kumhar, darzi jaisa paramparik kaam khud karte hain? (haan/nahi)",
 "pregnant_or_new_mother": "Kya aavedak garbhvati hain ya haal hi mein maa bani hain? (haan/nahi)",
 "first_child_or_second_girl": "Kya yeh pehla bachcha hai, ya doosra bachcha beti hai? (haan/nahi)",
 "street_vendor": "Kya aap rehdi, patri ya pheri lagate hain? (haan/nahi)",
 "urban_area": "Kya aap shahar ya uske aas-paas kaam karte hain? (haan/nahi)",
 "family_income": "Parivar ki saalana aay kitni hai? (rupaye mein, jaise 2 lakh)",
 "ever_married": "Kya aavedak vivahit, vidhwa ya talakshuda hain? (haan/nahi)",
 "has_daughter": "Kya parivar mein beti hai? (haan/nahi)",
 "children": "Parivar mein kitne bachche hain?",
}
OPS = {"is": lambda x, v: x is v, "min": lambda x, v: x >= v, "max": lambda x, v: x <= v, "eq": lambda x, v: x == v, "between": lambda x, v: v[0] <= x <= v[1]}

def check(scheme_id, profile):
    """Return status: eligible | not_eligible | need_info, with reasons or missing fields."""
    scheme = BY_ID[scheme_id]
    failed, missing = [], []
    for rule in scheme["rules"]:
        value = profile.get(rule["field"])
        if value is None:
            missing.append(rule["field"])
        elif not OPS[rule["op"]](value, rule["value"]):
            failed.append(rule["why"])
    status = "not_eligible" if failed else "need_info" if missing else "eligible"
    return {"scheme_id": scheme_id, "status": status, "failed": failed, "missing": missing, "source": scheme["source"]}
