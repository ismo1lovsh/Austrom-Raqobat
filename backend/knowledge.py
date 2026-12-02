"""Huquqlar bilim bazasi va qidiruv (TF-IDF), talabnoma shabloni."""
import json
from datetime import date

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

import config
from textnorm import norm

KB = json.load(open(config.DATA / "huquqlar.json", encoding="utf-8"))
ITEMS = [dict(x, bo_lim="huquq") for x in KB["huquqlar"]] + [dict(x, bo_lim="majburiyat") for x in KB["majburiyatlar"]]
_docs = [" ".join(x["uz"]) + " " + x["kalit"] + " " + " ".join(x["ru"]) + " " + " ".join(x["en"]) for x in ITEMS]
_vec = TfidfVectorizer(preprocessor=norm, analyzer="char_wb", ngram_range=(3, 5)).fit(_docs)
_mat = _vec.transform(_docs)


def search(q, k=3):
    s = cosine_similarity(_vec.transform([q]), _mat)[0]
    order = s.argsort()[::-1][:k]
    return [ITEMS[i] for i in order if s[i] > 0.05]


def context(q):
    return "\n".join(f"- {x['uz'][0]}: {x['uz'][1]}" for x in search(q, 4)) + f"\n(Manba: {KB['manba']}. {KB['eslatma']})"


def talabnoma(c: dict, ism: str = "") -> str:
    b = c.get("business") or {}
    sana = date.today().strftime("%d.%m.%Y")
    talab = {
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
    }.get(c.get("tur"), "huquqim buzilishini bartaraf etishingizni")
    return (f"{b.get('nom', 'Sotuvchi')} rahbariga\n"
            f"Iste'molchi: {ism or '_______________'}\n\n"
            f"TALABNOMA\n\n"
            f"Men {sana} sanasida sizning savdo nuqtangizda ({b.get('manzil', '')}) quyidagi holatga duch keldim:\n"
            f"{c.get('text', '').strip()}\n\n"
            f"{KB['manba']}ga asosan {talab} talab qilaman.\n\n"
            f"Talabim qanoatlantirilmasa, vakolatli davlat organlariga va sudga murojaat qilishga majbur bo'laman.\n"
            f"Ilova: dalillar (rasm, chek) — {len(c.get('files') or [])} ta.\n\n"
            f"Sana: {sana}            Imzo: ________\n"
            f"(Donishmand AI yordamida tayyorlandi — tavsiyaviy namuna)")
