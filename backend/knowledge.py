"""Huquqiy bilim bazasi.

1) data/huquqlar.json — huquq/majburiyat kartochkalari va tekshirilgan qonun moddalari (qisqa bayon)
2) data/articles.jsonl + docs.json — lex.uz dan yuklangan rasmiy qonun moddalari (catalog.json bo'yicha)
Qidiruv: TF-IDF (belgi n-gram), natija — aniq qonun nomi va modda raqami bilan.
"""
import json
import re
from datetime import date
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

import config
from textnorm import norm

ARTICLES = config.DATA / "articles.jsonl"   # lex.uz dan yuklangan moddalar (eski Donishmand formati)
DOCS = config.DATA / "docs.json"            # yuklangan hujjatlar ro'yxati
CATALOG = config.DATA / "catalog.json"      # qaysi qonunlar bazada bo'lishi kerak (lex.uz havolalari)
KB = json.load(open(config.DATA / "huquqlar.json", encoding="utf-8"))
ITEMS, LAWS = [], []          # kartochkalar, rasmiy qonun moddalari
_vec = _mat = _wvec = _wmat = None
_J = ["Hujjatga taklif yuborish", "Audioni tinglash", "Hujjat elementidan havola olish", "Oldingi tahrirga qarang",
      "Ҳужжатга таклиф юбориш", "Аудиони тинглаш", "Ҳужжат элементидан ҳавола олиш", "Олдинги таҳрирга қаранг"]
JUNK = re.compile("|".join(r"\s+".join(map(re.escape, j.split())) + r"\.?" for j in _J))
AMEND = re.compile(r"\((?:[^()]|\([^()]*\))*(?:tahririda|bilan qo.?shilgan|bilan chiqarilgan|таҳририда|киритилган)(?:[^()]|\([^()]*\))*\)")
MODDA_RX = re.compile(r"^\s*(\d+(?:-\d+)?)\s*[-–]?\s*(?:modda|модда|статья)\.?\s*(.*)$", re.I)
MODDA_RX2 = re.compile(r"^\s*(?:статья|article)\s+(\d+)\.?\s*(.*)$", re.I)


def clean(t, title=""):
    t = re.sub(r"\s+", " ", AMEND.sub("", JUNK.sub(" ", t or ""))).strip()
    if title:
        t = re.sub(r"^(" + re.escape(title.strip(" .")) + r"[\s.]*)+", "", t).strip()
    return t


def docs():
    return json.load(open(DOCS, encoding="utf-8")) if DOCS.exists() else []


def catalog():
    return json.load(open(CATALOG, encoding="utf-8")) if CATALOG.exists() else []


def read_articles():
    if not ARTICLES.exists():
        return []
    return [json.loads(l) for l in ARTICLES.read_text(encoding="utf-8").splitlines() if l.strip()]


def save_doc(short, title, url, arts, typ="", soha=""):
    """Hujjat moddalarini articles.jsonl ga yozadi (shu hujjatning eskisini almashtiradi) va docs.json ni yangilaydi."""
    keep = [a for a in read_articles() if a.get("doc") != short]
    for i, a in enumerate(arts):
        a.update(doc=short, code=title, url=url, order=a.get("order", i + 1), id=f"{short}-{a['number']}")
    with open(ARTICLES, "w", encoding="utf-8") as f:
        for a in keep + arts:
            f.write(json.dumps(a, ensure_ascii=False) + "\n")
    d = [x for x in docs() if x["short"] != short]
    d.append({"short": short, "title": title, "url": url, "type": typ, "soha": soha, "moddalar": len(arts)})
    json.dump(d, open(DOCS, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def delete_doc(short):
    keep = [a for a in read_articles() if a.get("doc") != short]
    with open(ARTICLES, "w", encoding="utf-8") as f:
        for a in keep:
            f.write(json.dumps(a, ensure_ascii=False) + "\n")
    json.dump([x for x in docs() if x["short"] != short], open(DOCS, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def _read(p: Path) -> str:
    if p.suffix.lower() == ".txt":
        return p.read_text(encoding="utf-8", errors="ignore")
    if p.suffix.lower() == ".docx":
        import docx
        return "\n".join(par.text for par in docx.Document(str(p)).paragraphs)
    if p.suffix.lower() == ".pdf":
        from pypdf import PdfReader
        return "\n".join((pg.extract_text() or "") for pg in PdfReader(str(p)).pages)
    return ""


def parse_file(p: Path):
    """Yuklangan fayl (.txt/.docx/.pdf) -> (nom, moddalar). Birinchi qator — qonun nomi."""
    lines = [l.rstrip() for l in _read(p).splitlines()]
    title = next((l.strip() for l in lines if l.strip()), p.stem)[:200]
    arts, cur = [], None
    for l in lines:
        m = MODDA_RX.match(l) or MODDA_RX2.match(l)
        if m:
            if cur:
                arts.append(cur)
            cur = {"number": m.group(1), "title": m.group(2).strip(" ."), "text": ""}
        elif cur is not None and l.strip():
            cur["text"] += l.strip() + "\n"
    if cur:
        arts.append(cur)
    return title, [a for a in arts if len(a["text"]) > 15]


def reload():
    global ITEMS, LAWS, _vec, _mat
    ITEMS = ([dict(x, bo_lim="huquq", manba=x.get("manba", KB["manba"])) for x in KB["huquqlar"]] +
             [dict(x, bo_lim="majburiyat", manba=x.get("manba", KB["manba"])) for x in KB["majburiyatlar"]] +
             [dict(x, bo_lim="qonun") for x in KB.get("qonunlar", [])])
    # sarlavha: katalogdagi toza nom, bo'lmasa lex.uz sarlavhasi (interfeys yozuvlarisiz)
    nom = {c["short"]: re.sub(r"\s*\(.*?(uchun|O'RQ).*?\)$", "", c["nom"]) if c["short"] != "MUROJAAT" else c["nom"] for c in catalog()}
    titles = {d["short"]: nom.get(d["short"]) or clean(d["title"]) for d in docs()}
    LAWS = []
    for a in read_articles():
        qonun = titles.get(a.get("doc")) or a.get("code") or a.get("doc")
        sar = clean(a.get("title", "")).strip(" .—")
        txt = clean(a.get("text", ""), sar)
        if len(txt) < 15:
            continue
        LAWS.append({"id": a["id"], "qonun": qonun, "fayl": a.get("doc"), "modda": a.get("number"), "sarlavha": sar, "matn": txt[:4000],
                     "manba": f"{qonun}, {a.get('number')}-modda", "bo_lim": "qonun_matni", "url": a.get("url"), "bob": a.get("bob", "")})
    docs_ = [" ".join(x["uz"]) + " " + x.get("kalit", "") + " " + " ".join(x["ru"]) for x in ITEMS] + \
            [f"{x['sarlavha']} {x['sarlavha']} {x['sarlavha']} {x['matn'][:1500]}" for x in LAWS]
    # gibrid qidiruv: belgi n-gram (imlo/qo'shimchalarga chidamli) + so'z (aniq atamalar)
    global _wvec, _wmat
    _vec = TfidfVectorizer(preprocessor=norm, analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True).fit(docs_)
    _mat = _vec.transform(docs_)
    _wvec = TfidfVectorizer(preprocessor=lambda t: re.sub(r"(lar|larni|ning|ni|ga|da|dan|ini|ish|ishdi|di|i)\b", "", norm(t)), sublinear_tf=True, min_df=1).fit(docs_)
    _wmat = _wvec.transform(docs_)
    global _bm
    _bm = BM25([tok(f"{x['sarlavha']} {x['sarlavha']} {x['sarlavha']} {x.get('bob', '')} {x['matn']}") for x in LAWS]) if LAWS else None


# ---- BM25 (qonun moddalari uchun): o'zbek so'zlari qo'shimchaga boy — o'zak taxminan birinchi 6 harf
import math
from collections import Counter

_bm = None


def tok(t):
    return [w[:6] for w in re.findall(r"[a-z0-9]+", norm(t).replace("'", "")) if len(w) > 1]


class BM25:
    def __init__(self, corpus, k1=1.5, b=0.75):
        self.k1, self.b = k1, b
        self.docs = [Counter(d) for d in corpus]
        self.lens = [len(d) for d in corpus]
        self.avg = sum(self.lens) / max(1, len(self.lens))
        df = Counter(t for d in self.docs for t in d)
        n = len(corpus)
        self.idf = {t: math.log((n - f + 0.5) / (f + 0.5) + 1) for t, f in df.items()}

    def scores(self, q, subset=None):
        out = {}
        for i in (subset if subset is not None else range(len(self.docs))):
            d, ln, sc = self.docs[i], self.lens[i], 0.0
            for t in q:
                f = d.get(t)
                if f:
                    sc += self.idf[t] * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * ln / self.avg))
            if sc > 0:
                out[i] = sc
        return out


def multi_search(queries, k_each=12, limit=40, docs_=None):
    """Bir nechta qidiruv so'rovi natijalarini birlashtiradi. docs_ — hujjat kodlari bilan cheklash."""
    if not _bm:
        return []
    subset = [i for i, x in enumerate(LAWS) if x["fayl"] in docs_] if docs_ else None
    W = {"IHHQ": 1.25, "OZIQ": 1.1, "REKLAMA": 1.1, "TEXNIK": 1.05, "RAQOBAT": 1.05, "MJTK": 1.05, "FK1": .95, "FK2": .95, "MUROJAAT": .9, "FPK": .85, "KONST": .8}
    best = {}
    for q in queries:
        sc = _bm.scores(tok(q), subset)
        for i in sc:
            sc[i] *= W.get(LAWS[i]["fayl"], 1)
        top = sorted(sc, key=sc.get, reverse=True)[:k_each]
        mx = max((sc[i] for i in top), default=1)
        for r, i in enumerate(top):
            best[i] = max(best.get(i, 0), sc[i] / mx - r * 0.01)
    return [LAWS[i] for i in sorted(best, key=best.get, reverse=True)[:limit]]


def by_id(ids):
    m = {x["id"]: x for x in LAWS}
    return [m[i] for i in ids if i in m]


def _scores(q):
    return 0.5 * cosine_similarity(_vec.transform([q]), _mat)[0] + 0.5 * cosine_similarity(_wvec.transform([q]), _wmat)[0]


def laws_summary():
    by = {}
    for x in LAWS:
        by.setdefault(x["fayl"], {"fayl": x["fayl"], "qonun": x["qonun"], "moddalar": 0, "url": x.get("url")})["moddalar"] += 1
    return list(by.values())


def search(q, k=3):
    """Kartochkalar (UI uchun)."""
    s = _scores(q)[:len(ITEMS)]
    return [ITEMS[i] for i in s.argsort()[::-1][:k] if s[i] > 0.05]


def search_laws(q, k=4):
    """Javob manbalari: rasmiy qonun moddalari va tekshirilgan bayonlar bitta reytingda.
    Iste'molchilar huquqlari qonuni (IHHQ) bazada bo'lsa, umumiy kartochkalar ishlatilmaydi."""
    s = _scores(q)
    n = len(ITEMS)
    rasmiy_ihhq = any(x["fayl"] == "IHHQ" for x in LAWS)
    # iste'molchi masalalarida asosiy qonunlar ustun turadi
    W = {"IHHQ": 1.35, "OZIQ": 1.15, "REKLAMA": 1.15, "TEXNIK": 1.1, "RAQOBAT": 1.05, "MJTK": 1.05,
         "FK1": 0.9, "FK2": 0.9, "MUROJAAT": 0.85, "FPK": 0.8, "KONST": 0.7}
    cand = [(s[n + i] * W.get(LAWS[i]["fayl"], 1), LAWS[i]) for i in range(len(LAWS)) if s[n + i] > 0.12]
    cand += [(s[i] * (0.9 if ITEMS[i]["bo_lim"] == "qonun" else 1), ITEMS[i]) for i in range(n)
             if s[i] > 0.08 and (ITEMS[i]["bo_lim"] == "qonun" or not rasmiy_ihhq)]
    cand.sort(key=lambda x: -x[0])
    if not cand:
        return []
    top = cand[0][0]
    return [x for sc, x in cand if sc >= 0.75 * top][:k]


def as_source(x):
    if x.get("bo_lim") == "qonun_matni":
        return {"id": x["id"], "nom": x["sarlavha"] or f"{x['modda']}-modda", "manba": x["manba"], "qisqa": f"{x['modda']}-modda", "matn": x["matn"][:600], "url": x.get("url")}
    q = "O'RQ-445, " + x["manba"].split(", ")[-1] if x["id"].startswith("q") else "Iste'molchilar huquqlarini himoya qilish to'g'risidagi Qonun"
    return {"id": x["id"], "nom": x["uz"][0], "manba": x["manba"], "qisqa": q, "url": x.get("url"), "matn": x["uz"][1]}


def context(q, items=None):
    items = items if items is not None else search_laws(q)
    out = []
    for x in items:
        if x.get("bo_lim") == "qonun_matni":
            out.append(f"- [{x['manba']}] {x['sarlavha']}: {x['matn'][:1500]}")
        else:
            out.append(f"- [{x['manba']}] {x['uz'][0]}: {x['uz'][1]}")
    return "\n".join(out)


reload()


# ------------------------------------------------------------------ hujjatlar
def _dalil_list(c):
    d = c.get("dalillar") or []
    if not d:
        return "yo'q"
    return "; ".join(f"{i + 1}) {x.get('nom', x.get('fayl'))} (SHA-256: {x.get('sha256', '')[:16]}…)" for i, x in enumerate(d))


TALAB = {
    "muddati_otgan": "muddati o'tgan mahsulotni sotuvdan olib qo'yishingizni va to'langan pulni qaytarishingizni",
    "sanitariya": "sanitariya qoidalari buzilishini bartaraf etishingizni va ko'rilgan zararni qoplashingizni",
    "chek_berilmadi": "xarid uchun belgilangan tartibda chek berishingizni",
    "karta_qabul_qilinmadi": "to'lovni bank kartasi orqali qo'shimcha haqsiz qabul qilishingizni",
    "sifatsiz_tovar": "nuqsonli tovarni almashtirib berishingizni yoki to'langan pulni qaytarishingizni",
    "pul_qaytarilmadi": "qaytarilgan tovar uchun to'langan pulni qaytarishingizni",
    "kafolat_rad": "kafolat majburiyatlarini bajarib, tovarni bepul ta'mirlashingizni",
    "notogri_reklama": "reklamada va'da qilingan shartlarni bajarishingizni",
    "narx_farqi": "narx yorlig'ida ko'rsatilgan narxda hisob-kitob qilishingizni va ortiqcha olingan summani qaytarishingizni",
    "yetkazilmadi": "buyurtmani yetkazib berishingizni yoki oldindan to'langan pulni qaytarishingizni",
    "tarozi": "kam tortilgan miqdorni qoplashingizni va tarozini sozlashingizni",
    "sertifikatsiz": "tovarning muvofiqlik sertifikatini taqdim etishingizni yoki pulni qaytarishingizni",
}


SALOM = re.compile(r"^\s*(assalomu\s+alaykum|assalom|salom|hurmatli\s+\w+|iltimos\s+yordam\s+bering)[\s,.!]*", re.I)
MUROJ = re.compile(r"\b(donishmand|donishman|donişmand)\s*(bobo|ai)?\b[\s,]*|\b(bobo|opa|aka|ustoz)\b[\s,!]*", re.I)
SAVOL_SOZ = re.compile(r"\b(nima\s+qil\w*|qanday\s+(talab|qil)\w*|qayerga\s+\w+|yordam\s+bering|maslahat\s+bering|nima\s+deysiz|bo.?ladimi|qanday\s+\w+\s+(bor|kerak))\b", re.I)


def holat(text):
    """Hujjat uchun holat bayoni: LLM bo'lsa — rasmiy uslubda; bo'lmasa — salom, murojaat va savollar olib tashlanadi."""
    t = (text or "").strip()
    try:
        import llm
        if llm.enabled():
            return llm.rasmiy(t)
    except Exception as e:
        print("rasmiy uslub xato:", e)
    t = MUROJ.sub("", SALOM.sub("", t))
    out = []
    for sent in re.split(r"(?<=[.!?])\s+", t):
        parts = [p for p in re.split(r",\s*", sent.strip()) if p and not SAVOL_SOZ.search(p)]
        sent = ", ".join(parts).strip(" ,.!?")
        if len(sent) > 3:
            out.append(sent[0].upper() + sent[1:] + ".")
    t = " ".join(out)
    t = re.sub(r"\bbuzilib qoldim\b", "buzilib qoldi", t)
    return t or (text or "")


def fio(user):
    return user.get("fio") if user else ""


def talabnoma(c: dict, user: dict | None = None, anonim: bool = False) -> str:
    b = c.get("business") or {}
    sana = date.today().strftime("%d.%m.%Y")
    talab = TALAB.get(c.get("tur"), "huquqim buzilishini bartaraf etishingizni")
    kim = ("Iste'molchi: anonim (Raqobat qo'mitasi orqali, Donishmand AI)\n\n" if anonim else
           f"Iste'molchi: {fio(user) or '_______________'}\nYashash joyi: {(user or {}).get('manzil', '_______________')}\n\n")
    return (f"{b.get('nom', 'Sotuvchi')} rahbariga\n"
            f"{kim}"
            f"TALABNOMA\n\n"
            f"Men {sana} sanasida sizning savdo nuqtangizda ({b.get('manzil', '')}) quyidagi holatga duch keldim:\n"
            f"{c.get('holat') or holat(c.get('text', ''))}\n\n"
            f"{KB['manba']}ga asosan {talab} talab qilaman.\n\n"
            f"Talabim qanoatlantirilmasa, vakolatli davlat organlariga va sudga murojaat qilishga majbur bo'laman.\n"
            f"Ilova (dalillar): {_dalil_list(c)}\n\n"
            f"Sana: {sana}            Imzo: {'Raqobat qo‘mitasida OneID orqali tasdiqlangan' if anonim else 'OneID orqali tasdiqlangan' if user else '________'}\n"
            f"(Donishmand AI yordamida tayyorlandi — tavsiyaviy namuna)")


def murojaat(c: dict, user: dict | None, organ_nomi: str, boshqarma: str) -> str:
    """Davlat organiga ariza — "Jismoniy va yuridik shaxslarning murojaatlari to'g'risida"gi Qonun 6-moddasi talablari asosida."""
    b = c.get("business") or {}
    u = user or {}
    sana = date.today().strftime("%d.%m.%Y")
    return (f"{organ_nomi}\n{boshqarma} boshlig'iga\n\n"
            f"Murojaatchi: {u.get('fio', '_______________')}\n"
            f"Tug'ilgan sana: {u.get('tugilgan', '__________')}\n"
            f"Yashash joyi: {u.get('manzil', '_______________')}\n"
            f"Aloqa: Donishmand AI ilovasi orqali (elektron)\n\n"
            f"ARIZA\n(iste'molchi huquqlari buzilishi to'g'risida)\n\n"
            f"Men {sana} sanasida {b.get('nom', '—')} (STIR {b.get('stir', '—')}; manzil: {b.get('manzil', '—')}) savdo nuqtasida "
            f"quyidagi holatga duch keldim:\n{c.get('holat') or holat(c.get('text', ''))}\n\n"
            f"AI tasnifi (tavsiyaviy): {c.get('tur_nomi', c.get('tur', ''))}; jiddiylik — {c.get('jiddiylik', '')}.\n\n"
            f"Yuqoridagilarni inobatga olib, holatni o'rganib, qonunchilikka muvofiq chora ko'rishingizni va natijasi haqida menga xabar berishingizni so'rayman.\n\n"
            f"Ilovalar (dalillar): {_dalil_list(c)}\n\n"
            f"Sana: {sana}\nImzo: {'OneID orqali elektron tasdiqlangan' if user else '________'}\n\n"
            f"Asos: \"Jismoniy va yuridik shaxslarning murojaatlari to'g'risida\"gi Qonun (O'RQ-445), 6-modda (murojaatga talablar); "
            f"ko'rib chiqish muddati — 28-modda (15 kun, qo'shimcha o'rganish talab qilinsa bir oygacha).")
