"""Claude (LLM) bilan ishlash: hujjat/rasmni o'qish va Donishmand bobo suhbati.

LLM faqat yordamchi: yo'naltirish qarorini o'zimiz o'qitgan model beradi.
Kalit bo'lmasa, tizim LLMsiz ham ishlaydi (OCR o'rniga qo'lda kiritish,
suhbatda bilim bazasidan javob).
"""
import base64
import json
import re
from datetime import date, datetime

import config

_client = None


def enabled():
    return bool(config.ANTHROPIC_API_KEY)


def client():
    global _client
    if _client is None:
        import anthropic
        _client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)
    return _client


OCR_PROMPT = """Rasmda (yoki PDFda) do'kon cheki, mahsulot yorlig'i yoki kafolat taloni bor.
Faqat JSON qaytar, boshqa hech narsa yozma:
{"turi": "chek" | "yorliq" | "kafolat" | "boshqa",
 "mahsulot": string|null,
 "yaroqlilik_muddati": "YYYY-MM-DD"|null,
 "ishlab_chiqarilgan": "YYYY-MM-DD"|null,
 "sotuvchi": string|null, "stir": string|null,
 "chek_raqami": string|null, "sana": "YYYY-MM-DD"|null, "summa": number|null,
 "fiskal": true|false|null,
 "kafolat_muddati": string|null,
 "izoh": "bir jumlada nima ko'rinayotgani"}
Agar maydon ko'rinmasa yoki aniq o'qilmasa — null. Taxmin qilma.
"fiskal" — chekda fiskal belgi/QR/fiskal modul raqami bormi."""


def _parse_date(s):
    if not s:
        return None
    for f in ("%Y-%m-%d", "%d.%m.%Y", "%d/%m/%Y"):
        try:
            return datetime.strptime(s, f).date()
        except ValueError:
            pass
    return None


def enrich(d: dict) -> dict:
    """Sanalarni bugungi kun bilan solishtirish — buni model emas, kod hisoblaydi."""
    y = _parse_date(d.get("yaroqlilik_muddati"))
    if y:
        diff = (date.today() - y).days
        d["muddati_otgan"] = diff > 0
        d["necha_kun"] = diff
    return d


def ocr(data: bytes, media_type: str) -> dict:
    if not enabled():
        return {"ok": False, "sabab": "llm_yoq"}
    b64 = base64.b64encode(data).decode()
    if media_type == "application/pdf":
        block = {"type": "document", "source": {"type": "base64", "media_type": "application/pdf", "data": b64}}
    else:
        block = {"type": "image", "source": {"type": "base64", "media_type": media_type, "data": b64}}
    msg = client().messages.create(model=config.CLAUDE_MODEL, max_tokens=600,
                                   messages=[{"role": "user", "content": [block, {"type": "text", "text": OCR_PROMPT}]}])
    txt = "".join(b.text for b in msg.content if b.type == "text")
    m = re.search(r"\{.*\}", txt, re.S)
    if not m:
        return {"ok": False, "sabab": "oqilmadi"}
    d = json.loads(m.group(0))
    d["ok"] = True
    return enrich(d)


LANG = {"uz": "o'zbek tilida (lotin yozuvida)", "uzc": "o'zbek tilida (kirill yozuvida)", "ru": "rus tilida", "en": "ingliz tilida"}

SYSTEM = """Sen — "Donishmand bobo", iste'molchilar huquqlari bo'yicha mehribon va dono maslahatchisan.
Qoidalar:
- Javobni {lang} ber. Qisqa: 3-6 jumla, oddiy so'zlar bilan, ovoz chiqarib o'qishga mos (ro'yxat va belgilarsiz).
- Faqat iste'molchi huquqlari, xarid, chek, kafolat, tovar qaytarish, reklama, sanitariya mavzularida maslahat ber.
- Javobni pastdagi "MANBALAR"dagi qonun normalariga asosla. Oxirgi jumla: "Qonuniy asos: …" — faqat MANBALARdagi hujjat nomi va moddasini yoz.
- Manbada yo'q modda raqami, muddat yoki summani o'ylab topma; agar manba umumiy bo'lsa, modda raqamini yozma.
- Maslahating tavsiyaviy ekanini unutma; murakkab holatda mutaxassis yoki rasmiy organga murojaatni tavsiya qil.
- Agar foydalanuvchi qonunbuzarlik haqida gapirsa, ilovadagi "Murojaat yuborish" orqali shikoyat qilishni taklif qil.
MANBALAR:
{ctx}"""


def chat(history: list, lang: str, ctx: str) -> str:
    msgs = [{"role": m["role"], "content": m["content"]} for m in history[-10:] if m.get("content")]
    msg = client().messages.create(model=config.CLAUDE_MODEL, max_tokens=500,
                                   system=SYSTEM.format(lang=LANG.get(lang, LANG["uz"]), ctx=ctx or "—"), messages=msgs)
    return "".join(b.text for b in msg.content if b.type == "text").strip()
