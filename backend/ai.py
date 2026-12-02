"""Tasniflash, yo'naltirish va tushuntirish (o'zimiz o'qitgan ML model)."""
import json
import subprocess
import sys

import joblib
import numpy as np

import config
from textnorm import norm

TAX = None
MODELS = None

TUR_NOMI = {
    "muddati_otgan": "Muddati o'tgan mahsulot", "sanitariya": "Sanitariya qoidalari buzilishi",
    "chek_berilmadi": "Chek berilmadi", "karta_qabul_qilinmadi": "Karta qabul qilinmadi",
    "sifatsiz_tovar": "Sifatsiz tovar", "pul_qaytarilmadi": "Pul qaytarilmadi", "kafolat_rad": "Kafolat rad etildi",
    "notogri_reklama": "Noto'g'ri reklama", "narx_farqi": "Narx farqi", "yetkazilmadi": "Buyurtma yetkazilmadi",
    "tarozi": "Tarozidan urish", "sertifikatsiz": "Sertifikatsiz / qalbaki tovar",
}
# Ikkinchi muammoni aniqlash uchun oddiy qoidalar (ML asosiy qarorni beradi, qoida — qo'shimcha signal)
import re
QOIDA = {
    "chek_berilmadi": re.compile(r"chek\w*( \w+)? (ber(ma|ish|il)\w*|yo q|yoq|bermay)|chek(siz| yo)"),
    "muddati_otgan": re.compile(r"(muddat\w*|srok\w*) (o tib|otib|tuga|o tgan|otgan|ot)"),
    "karta_qabul_qilinmadi": re.compile(r"(karta|terminal)\w* (qabul qilinma|orqali to lash|ishlama|o chir)|faqat naqd"),
    "tarozi": re.compile(r"tarozi|gramm kam|kam tort"),
}
ORGAN_QISQA = {"SES": "Sanitariya qo'mitasi", "SOLIQ": "Soliq qo'mitasi", "RAQOBAT": "Raqobat qo'mitasi", "OZSTANDART": "O'zstandart"}

ASOS_IZOH = {
    "arzimas": "Bu holat iste'molchi huquqining jiddiy buzilishi emas. Davlat organiga shikoyat o'rniga sotuvchi bilan muloyim kelishish tezroq natija beradi.",
    "tegishli_emas": "Bu masala iste'molchi huquqlari sohasiga kirmaydi, shuning uchun Raqobat qo'mitasi uni hal qila olmaydi. Boshqa yo'lni maslahat beraman.",
}


def kelishuv_xabari(text, biz_nom=""):
    return (f"Assalomu alaykum{', ' + biz_nom + ' jamoasi' if biz_nom else ''}! Bugun xarid paytida quyidagi holatga duch keldim: "
            f"{text.strip().rstrip('.')}. Iltimos, shunga e'tibor bersangiz — xizmatingizdan mamnun bo'lib qolishni istayman. Rahmat!")


def mantiqiy(text):
    """Mantiqiy tekshiruv: murojaat asoslimi (o'zimizning model)."""
    if MODELS is None:
        ensure_model()
    p = _probs("asos", text)
    return {"asos": p[0][0], "ishonch": round(p[0][1], 3), "ehtimollar": [(k, round(v, 3)) for k, v in p], "izoh": ASOS_IZOH.get(p[0][0])}


def ensure_model():
    """Model yo'q bo'lsa — dataset yaratib, o'qitib oladi (deploy paytida)."""
    global MODELS, TAX
    if not config.MODEL_PATH.exists():
        if not (config.DATA / "complaints_synth.csv").exists():
            subprocess.run([sys.executable, str(config.DATA / "gen_dataset.py")], check=True)
        subprocess.run([sys.executable, str(config.ROOT / "ml" / "train.py")], check=True)
    MODELS = joblib.load(config.MODEL_PATH)
    TAX = json.load(open(config.DATA / "taxonomy.json", encoding="utf-8"))


def _probs(task, text):
    m = MODELS[task]
    p = m.predict_proba([text])[0]
    order = np.argsort(-p)
    return [(str(m.classes_[i]), float(p[i])) for i in order]


def _top_words(task, label, text, k=4):
    """Qaror uchun eng ko'p hissa qo'shgan so'zlar (so'z TF-IDF qismidan)."""
    pipe = MODELS[task]
    vec = pipe.named_steps["f"].transformer_list[0][1]
    clf = pipe.named_steps["m"]
    ci = list(clf.classes_).index(label)
    x = vec.transform([text])
    n_w = len(vec.vocabulary_)
    coef = clf.coef_[ci][:n_w]
    idx = x.nonzero()[1]
    sc = sorted(((x[0, i] * coef[i], i) for i in idx), reverse=True)
    inv = {v: k_ for k_, v in vec.vocabulary_.items()}
    return [inv[i] for s, i in sc[:k] if s > 0]


def classify(text: str, ocr: dict | None = None) -> dict:
    if MODELS is None:
        ensure_model()
    text = (text or "").strip()
    organ = _probs("organ", text)
    tur = _probs("tur", text)
    jid = _probs("jiddiylik", text)
    # asosiy organ + ikkinchi muammo (masalan: muddati o'tgan + chek yo'q -> SES va Soliq)
    organlar = [organ[0][0]]
    sabablar = {organ[0][0]: tur[0][0]}
    for t, p in tur[1:3]:
        o = TAX["turlar"][t]
        if p >= 0.18 and o not in organlar:
            organlar.append(o); sabablar[o] = t
    nt = norm(text).replace("'", " ")
    for t, rx in QOIDA.items():
        o = TAX["turlar"][t]
        if rx.search(nt) and o not in organlar:
            organlar.append(o); sabablar[o] = t
    # OCR dalillari: yorliqda muddat o'tgan bo'lsa yoki chek fiskal bo'lmasa
    ocr = ocr or {}
    if ocr.get("muddati_otgan") and "SES" not in organlar:
        organlar.insert(0, "SES"); sabablar["SES"] = "muddati_otgan"
    if ocr.get("turi") == "chek" and ocr.get("fiskal") is False and "SOLIQ" not in organlar:
        organlar.append("SOLIQ"); sabablar["SOLIQ"] = "chek_berilmadi"
    jiddiylik = jid[0][0]
    if ocr.get("muddati_otgan") and jiddiylik == "past":
        jiddiylik = "o'rta"
    mt = mantiqiy(text)
    # qoida yoki ishonchli tasnif iste'molchi huquqi buzilishini ko'rsatsa — "tegishli emas" deb rad etmaymiz
    if mt["asos"] == "tegishli_emas" and (any(rx.search(nt) for rx in QOIDA.values()) or organ[0][1] >= 0.8) and mt["ishonch"] < 0.9:
        mt.update(asos="asosli", izoh=None)
    if ocr.get("muddati_otgan"):  # hujjat bilan tasdiqlangan dalil — asosli
        mt.update(asos="asosli", izoh=None)
    return {
        "mantiqiy": mt,
        "organ": organlar[0], "organlar": organlar,
        "yo_nalish": [{"organ": o, "nomi": TAX["organlar"][o], "qisqa": ORGAN_QISQA[o], "sabab": TUR_NOMI[sabablar[o]]} for o in organlar],
        "tur": tur[0][0], "tur_nomi": TUR_NOMI[tur[0][0]], "jiddiylik": jiddiylik,
        "ishonch": round(organ[0][1], 3),
        "ehtimollar": {"organ": [(k, round(v, 3)) for k, v in organ], "tur": [(k, round(v, 3)) for k, v in tur[:4]],
                       "jiddiylik": [(k, round(v, 3)) for k, v in jid]},
        "kalit_sozlar": _top_words("organ", organlar[0], text),
        "inson_tekshiruvi": organ[0][1] < 0.6,
        "izoh": "AI tavsiyasi. Yakuniy qarorni mas'ul xodim qabul qiladi.",
    }


def soha_taxmin(text: str) -> str:
    t = norm(text)
    for soha, keys in {"onlayn savdo": ["onlayn", "sayt", "buyurtma", "instagram", "yetkaz"],
                       "kafe": ["kafe", "restoran", "oshxona", "ovqat", "fastfud"], "dorixona": ["dori", "vitamin", "dorixona"],
                       "elektronika": ["telefon", "noutbuk", "televizor", "planshet", "quloqchin", "smart"],
                       "maishiy texnika": ["muzlatgich", "kir yuvish", "changyutgich", "konditsioner", "dazmol", "plita", "choynak"],
                       "kiyim": ["kiyim", "ko ylak", "koylak", "kurtka", "poyabzal"], "qurilish": ["kafel", "smesitel", "qurilish"],
                       "oziq-ovqat": ["sut", "non", "go sht", "gosht", "kolbasa", "pishloq", "qatiq", "sharbat", "tovuq"]}.items():
        if any(k in t for k in keys):
            return soha
    return "boshqa"
