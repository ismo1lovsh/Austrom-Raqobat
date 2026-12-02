"""Narx tafovuti: chekdagi narxni referent (cheklangan chakana) narx bilan solishtirish.

Hozir faol kategoriya — dori-darmon (data/referent_narxlar.csv, 12 700+ qadoq).
Boshqa kategoriyalar (maishiy texnika, oziq-ovqat va h.k.) — "tez kunda".
"""
import csv
import json
import re
import time

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel

import config
from textnorm import norm

KATEGORIYALAR = [
    {"id": "dori", "nom": "Dori-darmon", "holat": "faol", "izoh": "Referent narxlar ro'yxati asosida"},
    {"id": "maishiy", "nom": "Maishiy texnika", "holat": "tez_kunda"},
    {"id": "oziq", "nom": "Oziq-ovqat", "holat": "tez_kunda"},
    {"id": "qurilish", "nom": "Qurilish mollari", "holat": "tez_kunda"},
    {"id": "kiyim", "nom": "Kiyim-kechak", "holat": "tez_kunda"},
    {"id": "yoqilgi", "nom": "Yoqilg'i", "holat": "tez_kunda"},
]

DORI, _vec, _mat, _by_id = [], None, None, {}


def load():
    global DORI, _vec, _mat, _by_id
    p = config.DATA / "referent_narxlar.csv"
    if not p.exists():
        return
    DORI = list(csv.DictReader(open(p, encoding="utf-8")))
    for d in DORI:
        d["chakana"] = float(d["chakana"]); d["id"] = int(d["id"])
    _by_id = {d["id"]: d for d in DORI}
    docs = [f"{d['marka']} {d['qadoq']} {d['mnn']}" for d in DORI]
    _vec = TfidfVectorizer(preprocessor=norm, analyzer="char_wb", ngram_range=(2, 4), sublinear_tf=True, min_df=1).fit(docs)
    _mat = _vec.transform(docs)


def search(q, k=8):
    if not DORI or not q.strip():
        return []
    s = linear_kernel(_vec.transform([q]), _mat)[0]
    idx = s.argsort()[::-1][:k]
    return [dict(DORI[i], oxshashlik=round(float(s[i]), 3)) for i in idx if s[i] > 0.05]


def check_item(it):
    """it: {nom, narx (bir dona/qadoq uchun to'langan), soni, ref_id?}"""
    ref = _by_id.get(int(it["ref_id"])) if it.get("ref_id") else None
    nomzod = [] if ref else search(it.get("nom", ""), 3)
    # avtomatik moslash faqat ishonchli bo'lsa; aks holda foydalanuvchi nomzodlardan tanlaydi
    if not ref and nomzod and nomzod[0]["oxshashlik"] >= 0.5 and (len(nomzod) < 2 or nomzod[0]["oxshashlik"] - nomzod[1]["oxshashlik"] >= 0.05
                                                                   or abs(nomzod[0]["chakana"] - nomzod[1]["chakana"]) < 1):
        ref = nomzod[0]
    paid = float(it.get("narx") or 0)
    if not ref or paid <= 0:
        return {"nom": it.get("nom"), "holat": "tanlang" if nomzod else "topilmadi", "nomzodlar": nomzod, "tolangan": paid, "soni": it.get("soni", 1)}
    farq = round(paid - ref["chakana"], 2)
    foiz = round(100 * farq / ref["chakana"], 1)
    return {"nom": it.get("nom") or ref["marka"], "ref": ref, "tolangan": paid, "referent": ref["chakana"], "farq": farq, "foiz": foiz,
            "soni": it.get("soni", 1), "jami_farq": round(farq * float(it.get("soni") or 1), 2),
            "holat": "oshirilgan" if farq > max(1, ref["chakana"] * 0.005) else "me'yorda", "nomzodlar": nomzod[1:] if nomzod else []}


CHEK_PROMPT = """Rasmda dorixona cheki. Faqat JSON qaytar:
{"dorixona": string|null, "stir": string|null, "sana": "YYYY-MM-DD"|null,
 "qatorlar": [{"nom": "dori nomi va qadog'i, chekdagidek", "soni": number, "narx": number (BIR DONA/qadoq narxi, so'm), "jami": number|null}]}
Ko'rinmagan maydon — null. Taxmin qilma."""


def ocr_chek(data: bytes, media_type: str):
    import base64
    import llm
    if not llm.enabled():
        return None
    b64 = base64.b64encode(data).decode()
    block = ({"type": "document", "source": {"type": "base64", "media_type": "application/pdf", "data": b64}} if media_type == "application/pdf"
             else {"type": "image", "source": {"type": "base64", "media_type": media_type, "data": b64}})
    msg = llm.client().messages.create(model=config.CLAUDE_MODEL, max_tokens=1200,
                                       messages=[{"role": "user", "content": [block, {"type": "text", "text": CHEK_PROMPT}]}])
    txt = "".join(b.text for b in msg.content if b.type == "text")
    m = re.search(r"\{.*\}", txt, re.S)
    return json.loads(m.group(0)) if m else None


# ------------------------------------------------------------------ saqlash va monitoring
SCHEMA = """CREATE TABLE IF NOT EXISTS narx_tekshiruv(
  id INTEGER PRIMARY KEY AUTOINCREMENT, created REAL, device TEXT, user_id TEXT, business_id INTEGER,
  ref_id INTEGER, nom TEXT, referent REAL, tolangan REAL, farq REAL, foiz REAL, soni REAL, demo INTEGER DEFAULT 0)"""


def save(con, results, business_id, device, user_id, demo=0, created=None):
    for r in results:
        if r.get("holat") != "oshirilgan":
            continue
        con.execute("INSERT INTO narx_tekshiruv(created,device,user_id,business_id,ref_id,nom,referent,tolangan,farq,foiz,soni,demo) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
                    (created or time.time(), device, user_id, business_id, r["ref"]["id"], r["ref"]["marka"], r["referent"], r["tolangan"], r["farq"], r["foiz"], r.get("soni", 1), demo))


def seed(con, bizlar, rnd):
    """Panel uchun namunaviy tekshiruvlar (dorixonalar, real referent narxlar bilan)."""
    farm = [b for b in bizlar if b["soha"] == "dorixona"]
    if not farm or not DORI:
        return
    now = time.time()
    for b in farm:
        yomon = rnd.random() < .4
        for _ in range(rnd.randint(3, 14) if yomon else rnd.randint(0, 3)):
            d = rnd.choice(DORI)
            f = rnd.uniform(.05, .45) if yomon else rnd.uniform(.01, .08)
            paid = round(d["chakana"] * (1 + f), -2)
            r = {"holat": "oshirilgan", "ref": d, "referent": d["chakana"], "tolangan": paid, "farq": round(paid - d["chakana"], 2),
                 "foiz": round(100 * (paid - d["chakana"]) / d["chakana"], 1), "soni": 1}
            save(con, [r], b["id"], "demo", None, 1, now - rnd.uniform(0, 25) * 86400)


load()
