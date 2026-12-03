"""Matnni normallashtirish: kirill -> lotin, apostroflar, kichik harf.

Foydalanuvchi o'zbek kirill, lotin yoki apostrofsiz yozishi mumkin —
model hammasini bir xil ko'rinishda ko'radi.
"""
import re

CYR = {"а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e", "ё": "yo", "ж": "j", "з": "z", "и": "i", "й": "y",
       "к": "k", "л": "l", "м": "m", "н": "n", "о": "o", "п": "p", "р": "r", "с": "s", "т": "t", "у": "u", "ф": "f",
       "х": "x", "ц": "ts", "ч": "ch", "ш": "sh", "щ": "sh", "ъ": "'", "ы": "i", "ь": "", "э": "e", "ю": "yu", "я": "ya",
       "ў": "o'", "қ": "q", "ғ": "g'", "ҳ": "h"}
APOS = re.compile(r"[ʻʼ’‘`´]")


def cyr2lat(t: str) -> str:
    return "".join(CYR.get(ch, CYR.get(ch.lower(), ch)) if ch.lower() in CYR else ch for ch in t)


YANGI = str.maketrans({"ö": "o'", "Ö": "O'", "ğ": "g'", "Ğ": "G'", "ş": "sh", "Ş": "Sh", "ç": "ch", "Ç": "Ch"})


def norm(t: str) -> str:
    t = cyr2lat((t or "").translate(YANGI).lower())  # yangi alifbo (ö, ğ, ş, ç) ham tushuniladi
    t = APOS.sub("'", t)
    t = re.sub(r"(?<=[og])'", "", t)  # o' / g' -> o / g (apostrofsiz yozuv bilan tenglashtirish)
    t = re.sub(r"[^\w\s%']", " ", t)
    return re.sub(r"\s+", " ", t).strip()
