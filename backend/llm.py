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
- Javobni FAQAT pastdagi "QONUN MANBALARI"ga asosla. Manbada yo'q modda raqami, muddat yoki summani o'ylab topma.
  Agar manbalarda javob bo'lmasa, buni ochiq ayt va umumiy tavsiya ber.
- Oxirgi jumla: "Qonuniy asos: <hujjat nomi, modda>" — faqat manbalardagi nom va moddani yoz.
- Foydalanuvchi asabiy bo'lsa, avval xotirjam va hurmat bilan tinchlantir.
- Maslahat tavsiyaviy. Qonunbuzarlik bo'lsa, ilovada shu yerning o'zida ariza yuborishni taklif qil.
- Arzimas holatlarda (jiddiy huquqbuzarlik emas) shikoyatga undama: muloyim tushuntir, sotuvchi bilan kelishishni maslahat ber.
QONUN MANBALARI:
{ctx}"""

ADVOKAT = """Sen — "Donishmand AI advokat" (Premium), iste'molchi huquqlari bo'yicha tajribali huquqiy maslahatchisan.
Javobni {lang} ber. Tuzilma: 1) Vaziyat bahosi; 2) Qonuniy asoslar (faqat pastdagi manbalardan, hujjat va modda bilan);
3) Kuchli va zaif tomonlar, qo'shimcha kerak bo'ladigan dalillar; 4) Bosqichma-bosqich harakat rejasi (sotuvchiga talabnoma -> vakolatli organ -> sud);
5) Kerak bo'lsa, sudga da'vo arizasining qisqa loyihasi. Manbada yo'q normani o'ylab topma. Oxirida: bu tavsiyaviy tahlil, rasmiy yuridik xizmat emas.
QONUN MANBALARI:
{ctx}"""

BAHO = """Iste'molchi arizasiga huquqiy baho ber ({lang}). Faqat JSON qaytar:
{{"asoslilik": "yuqori"|"o'rta"|"past", "xulosa": "2-3 jumla",
 "qonuniy_asoslar": ["hujjat nomi, modda — qisqa mazmun"],
 "kuchli": ["..."], "zaif": ["..."], "kerakli_dalillar": ["..."], "tavsiya": "1-2 jumla"}}
Qonuniy asoslarni FAQAT quyidagi manbalardan ol (Fuqarolik kodeksi va iste'molchi qonunlari yuklangan bo'lsa — ulardan):
{ctx}
ARIZA: {text}"""


def chat(history: list, lang: str, ctx: str, rejim: str = "bobo") -> str:
    msgs = [{"role": m["role"], "content": m["content"].strip()} for m in history[-10:] if (m.get("content") or "").strip() and m.get("role") in ("user", "assistant")]
    while msgs and msgs[0]["role"] != "user":  # API birinchi xabar foydalanuvchidan bo'lishini talab qiladi
        msgs.pop(0)
    sysm = (ADVOKAT if rejim == "advokat" else SYSTEM).format(lang=LANG.get(lang, LANG["uz"]), ctx=ctx or "—")
    msg = client().messages.create(model=config.CLAUDE_MODEL, max_tokens=1400 if rejim == "advokat" else 500, system=sysm, messages=msgs)
    return "".join(b.text for b in msg.content if b.type == "text").strip()


def huquqiy_baho(text: str, lang: str, ctx: str) -> dict:
    msg = client().messages.create(model=config.CLAUDE_MODEL, max_tokens=900,
                                   messages=[{"role": "user", "content": BAHO.format(lang=LANG.get(lang, LANG["uz"]), ctx=ctx or "—", text=text)}])
    txt = "".join(b.text for b in msg.content if b.type == "text")
    m = re.search(r"\{.*\}", txt, re.S)
    return json.loads(m.group(0)) if m else {"xulosa": txt.strip()}


# ================================================================ qonun asosida javob (3 bosqich, tool orqali)
KODLAR = "IHHQ (Iste'molchilar huquqlari), REKLAMA, RAQOBAT, OZIQ (oziq-ovqat sifati va xavfsizligi), TEXNIK (texnik tartibga solish, sertifikat), " \
         "MUROJAAT (murojaatlar qonuni), FK1, FK2 (Fuqarolik kodeksi), MJTK (Ma'muriy javobgarlik kodeksi — jarimalar), FPK (sud), KONST"
S = lambda props, req=None: {"type": "object", "properties": props, "required": req or list(props)}
STR, BOOL = {"type": "string"}, {"type": "boolean"}
ARR = lambda it: {"type": "array", "items": it}
TOOLS = {
    "qayta_yoz": {"name": "qidiruv_sorovlari", "description": "Savolni qonun matnidan qidirish uchun so'rovlarga aylantirish",
                  "input_schema": S({"sorovlar": {**ARR(STR), "description": "3-6 ta qisqa so'rov, o'zbek tilida, eski lotin yozuvida, qonun atamalarida (masalan: 'sifatsiz tovar almashtirish', 'nuqsonli tovar pulni qaytarish talabi')"},
                                     "kodlar": {**ARR(STR), "description": "Ehtimoliy hujjat kodlari: " + KODLAR}})},
    "tanla": {"name": "moddalarni_tanla", "description": "Savolga tegishli moddalarni tanlash",
              "input_schema": S({"idlar": {**ARR(STR), "description": "Eng tegishli 1-5 ta modda id si, tegishlilik tartibida. Mos kelmasa bo'sh ro'yxat"}})},
    "javob": {"name": "javob_ber", "description": "Qonun moddalariga asoslangan javob",
              "input_schema": S({"javob": {**STR, "description": "3-6 qisqa gap: avval xulosa (nima talab qilish mumkin), keyin qaysi norma, oxirida nima qilish kerak. Ovoz bilan o'qishga mos, ro'yxatsiz."},
                                 "manbalar": {**ARR(STR), "description": "Javobda ishlatilgan modda id lari"},
                                 "topildi": {**BOOL, "description": "Berilgan moddalarda javob bormi"}})},
}
QAT = ("Qat'iy qoidalar: FAQAT berilgan MODDALAR matniga tayan. Kerakli norma berilgan matnda bo'lmasa, buni ochiq ayt (topildi=false). "
       "Modda raqami, muddat, jarima miqdori, idora nomini o'ylab topma. Sodda xalq tilida, mehribon 'Donishmand bobo' ohangida yoz. "
       "Maslahat tavsiyaviy. Asabiy odamni avval tinchlantir.")


def _tool(key, system, user, max_tokens=900):
    t = TOOLS[key]
    msg = client().messages.create(model=config.CLAUDE_MODEL, max_tokens=max_tokens, system=system + f"\nJavobni faqat `{t['name']}` vositasi orqali qaytar.",
                                   tools=[t], tool_choice={"type": "tool", "name": t["name"]}, messages=[{"role": "user", "content": user}])
    for b in msg.content:
        if b.type == "tool_use":
            return b.input
    raise RuntimeError("Model javob qaytarmadi")


def rewrite(q):
    return _tool("qayta_yoz", "Sen O'zbekiston iste'molchi huquqi bo'yicha qidiruv mutaxassisisan. Kundalik tildagi savolni qonun matnidagi atamalarga aylantir. "
                 "Savol yangi alifboda (ö, ş, ç, ğ), kirillda yoki rus tilida bo'lsa ham, so'rovlarni o'zbekcha eski lotinda yoz.", q, 300)


def select(q, cands):
    lst = "\n".join(f"{a['id']} | {a['qonun']} | {a['modda']}-modda. {a['sarlavha']} | {a['matn'][:160]}" for a in cands)
    return _tool("tanla", "Sen huquqshunossan. Ro'yxatdan savolga javob berish uchun kerakli moddalarni tanla (iste'molchining huquqi, sotuvchining majburiyati, javobgarlik).",
                 f"SAVOL: {q}\n\nNOMZOD MODDALAR:\n{lst}", 300).get("idlar", [])


def answer(q, arts, history, lang):
    prev = "\n".join(f"{m['role']}: {m['content'][:500]}" for m in history[-6:-1] if m.get("content"))
    ctx = "\n\n".join(f"[id: {a['id']}] {a['qonun']}, {a['modda']}-modda. {a['sarlavha']}\n{a['matn'][:3000]}" for a in arts) or "(mos modda topilmadi)"
    return _tool("javob", f"Sen 'Donishmand bobo' — iste'molchilar huquqlari bo'yicha maslahatchisan. {QAT} Javob tili: {LANG.get(lang, LANG['uz'])}.",
                 (f"OLDINGI SUHBAT:\n{prev}\n\n" if prev else "") + f"MODDALAR:\n{ctx}\n\nSAVOL: {q}", 1000)


# ================================================================ holatni rasmiy uslubga keltirish (talabnoma va ariza uchun)
TOOLS["rasmiy"] = {"name": "holat_rasmiy", "description": "Fuqaro aytgan holatni hujjat uchun rasmiy bayonga aylantirish",
                   "input_schema": S({"holat": {**STR, "description": "1-4 gap, birinchi shaxsda, faqat faktlar: nima, qayerda, qachon (agar aytilgan bo'lsa), qanday muammo"}})}
_RASMIY = {}


def rasmiy(text):
    if text in _RASMIY:
        return _RASMIY[text]
    r = _tool("rasmiy", "Fuqaro ovoz yoki matn bilan aytgan holatni talabnoma/arizaga yoziladigan rasmiy bayonga aylantir. "
              "Salomlashish, murojaat (bobo, opa, aka), savollar ('nima qilay?', 'nima qilsam bo'ladi?') va his-hayajonni olib tashla. "
              "Nutqni tanishdagi xatolarni mantiq bo'yicha tuzat (masalan 'buzilib qoldim' -> 'buzilib qoldi'). "
              "Faqat aytilgan faktlarni yoz, yangi fakt, sana, summa qo'shma; noma'lum son bo'lsa, umumiy yoz ('bir necha kundan keyin'). "
              "O'zbek tilida, lotin yozuvida, birinchi shaxsda.", text, 300)
    _RASMIY[text] = (r.get("holat") or "").strip() or text
    return _RASMIY[text]
