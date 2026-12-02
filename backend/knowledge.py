"""Huquqiy bilim bazasi.

1) data/huquqlar.json — huquq/majburiyat kartochkalari va tekshirilgan qonun moddalari (qisqa bayon)
2) data/qonunlar/*.txt|.docx|.pdf — jamoa yuklagan rasmiy qonun matnlari; moddalarga ajratiladi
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

LAWS_DIR = config.DATA / "qonunlar"
KB = json.load(open(config.DATA / "huquqlar.json", encoding="utf-8"))
ITEMS, LAWS = [], []          # kartochkalar, yuklangan qonun moddalari
_vec = _mat = None
_J = ["Hujjatga taklif yuborish", "Audioni tinglash", "Hujjat elementidan havola olish", "Oldingi tahrirga qarang",
      "Ҳужжатга таклиф юбориш", "Аудиони тинглаш", "Ҳужжат элементидан ҳавола олиш", "Олдинги таҳрирга қаранг"]
JUNK = re.compile("|".join(r"\s+".join(map(re.escape, j.split())) + r"\.?" for j in _J))
MODDA_RX = re.compile(r"^\s*(\d+)\s*[-–]?\s*(?:modda|модда|статья)\.?\s*(.*)$", re.I)
MODDA_RX2 = re.compile(r"^\s*(?:статья|article)\s+(\d+)\.?\s*(.*)$", re.I)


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


def parse_law(p: Path):
    lines = [l.rstrip() for l in _read(p).splitlines()]
    title = next((l.strip() for l in lines if l.strip()), p.stem)[:200]
    url = next((l.split(":", 1)[1].strip() for l in lines[:5] if l.lower().startswith("manba:")), None)
    arts, cur = [], None
    for l in lines:
        m = MODDA_RX.match(l) or MODDA_RX2.match(l)
        if m:
            if cur:
                arts.append(cur)
            cur = {"modda": m.group(1), "sarlavha": m.group(2).strip(), "matn": []}
        elif cur is not None and l.strip():
            cur["matn"].append(l.strip())
    if cur:
        arts.append(cur)
    out = []
    for a in arts:
        txt = re.sub(r"\s+", " ", JUNK.sub(" ", " ".join(a["matn"]))).strip()
        txt = re.sub(r"\((?:[^()]|\([^()]*\))*(?:tahririda|bilan qo.?shilgan|bilan chiqarilgan|таҳририда|киритилган)(?:[^()]|\([^()]*\))*\)", "", txt).strip()
        if a["sarlavha"]:
            txt = re.sub(r"^(" + re.escape(a["sarlavha"].strip(" .")) + r"[\s.]*)+", "", txt).strip()  # takrorlangan sarlavha
        if len(txt) < 20:
            continue
        out.append({"id": f"{p.stem}:{a['modda']}", "qonun": title, "fayl": p.name, "modda": a["modda"], "sarlavha": JUNK.sub("", a["sarlavha"]).strip(" .—"),
                    "matn": txt[:4000], "manba": f"{title}, {a['modda']}-modda", "bo_lim": "qonun_matni", "url": url})
    return title, out


def reload():
    global ITEMS, LAWS, _vec, _mat
    ITEMS = ([dict(x, bo_lim="huquq", manba=x.get("manba", KB["manba"])) for x in KB["huquqlar"]] +
             [dict(x, bo_lim="majburiyat", manba=x.get("manba", KB["manba"])) for x in KB["majburiyatlar"]] +
             [dict(x, bo_lim="qonun") for x in KB.get("qonunlar", [])])
    LAWS = []
    LAWS_DIR.mkdir(parents=True, exist_ok=True)
    for p in sorted(LAWS_DIR.iterdir()):
        if p.suffix.lower() in (".txt", ".docx", ".pdf"):
            try:
                LAWS += parse_law(p)[1]
            except Exception as e:
                print("qonun o'qilmadi:", p.name, e)
    docs = [" ".join(x["uz"]) + " " + x.get("kalit", "") + " " + " ".join(x["ru"]) for x in ITEMS] + \
           [f"{x['sarlavha']} {x['sarlavha']} {x['sarlavha']} {x['matn'][:1500]}" for x in LAWS]
    _vec = TfidfVectorizer(preprocessor=norm, analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True).fit(docs)
    _mat = _vec.transform(docs)


def laws_summary():
    by = {}
    for x in LAWS:
        by.setdefault(x["fayl"], {"fayl": x["fayl"], "qonun": x["qonun"], "moddalar": 0, "url": x.get("url")})["moddalar"] += 1
    return list(by.values())


def search(q, k=3):
    """Kartochkalar (UI uchun)."""
    s = cosine_similarity(_vec.transform([q]), _mat)[0][:len(ITEMS)]
    return [ITEMS[i] for i in s.argsort()[::-1][:k] if s[i] > 0.05]


def search_laws(q, k=4):
    """Javob uchun manbalar: avval yuklangan rasmiy qonun moddalari, keyin tekshirilgan qisqa bayonlar."""
    s = cosine_similarity(_vec.transform([q]), _mat)[0]
    n = len(ITEMS)
    law_hits = [(s[n + i], LAWS[i]) for i in range(len(LAWS)) if s[n + i] > 0.08]
    law_hits.sort(key=lambda x: -x[0])
    # rasmiy qonunlar yuklangan bo'lsa, umumiy kartochkalar javob manbai sifatida ishlatilmaydi (faqat tekshirilgan modda bayonlari)
    card_hits = [(s[i], ITEMS[i]) for i in range(n) if s[i] > 0.06 and (not LAWS or ITEMS[i]["bo_lim"] == "qonun")]
    card_hits.sort(key=lambda x: -x[0])
    res = [x for _, x in law_hits[:k]]
    for _, x in card_hits:
        if len(res) >= k:
            break
        res.append(x)
    return res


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


def fio(user):
    return user.get("fio") if user else ""


def talabnoma(c: dict, user: dict | None = None) -> str:
    b = c.get("business") or {}
    sana = date.today().strftime("%d.%m.%Y")
    talab = TALAB.get(c.get("tur"), "huquqim buzilishini bartaraf etishingizni")
    return (f"{b.get('nom', 'Sotuvchi')} rahbariga\n"
            f"Iste'molchi: {fio(user) or '_______________'}\n"
            f"Yashash joyi: {(user or {}).get('manzil', '_______________')}\n\n"
            f"TALABNOMA\n\n"
            f"Men {sana} sanasida sizning savdo nuqtangizda ({b.get('manzil', '')}) quyidagi holatga duch keldim:\n"
            f"{c.get('text', '').strip()}\n\n"
            f"{KB['manba']}ga asosan {talab} talab qilaman.\n\n"
            f"Talabim qanoatlantirilmasa, vakolatli davlat organlariga va sudga murojaat qilishga majbur bo'laman.\n"
            f"Ilova (dalillar): {_dalil_list(c)}\n\n"
            f"Sana: {sana}            Imzo: {'OneID orqali tasdiqlangan' if user else '________'}\n"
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
            f"quyidagi holatga duch keldim:\n{c.get('text', '').strip()}\n\n"
            f"AI tasnifi (tavsiyaviy): {c.get('tur_nomi', c.get('tur', ''))}; jiddiylik — {c.get('jiddiylik', '')}.\n\n"
            f"Yuqoridagilarni inobatga olib, holatni o'rganib, qonunchilikka muvofiq chora ko'rishingizni va natijasi haqida menga xabar berishingizni so'rayman.\n\n"
            f"Ilovalar (dalillar): {_dalil_list(c)}\n\n"
            f"Sana: {sana}\nImzo: {'OneID orqali elektron tasdiqlangan' if user else '________'}\n\n"
            f"Asos: \"Jismoniy va yuridik shaxslarning murojaatlari to'g'risida\"gi Qonun (O'RQ-445), 6-modda (murojaatga talablar); "
            f"ko'rib chiqish muddati — 28-modda (15 kun, qo'shimcha o'rganish talab qilinsa bir oygacha).")
