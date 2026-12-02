"""Hayajon (asabiylik) belgilari: matn + ovoz balandligi.

Maqsad — faqat kerak bo'lganda (ruhiy bosim sezilganda) bobo avval tinchlantirib,
keyin savolni qayta so'raydi. Har safar emas: suhbatda yaqinda tinchlantirgan bo'lsa takrorlanmaydi.
"""
import re

from textnorm import norm

SOZLAR = ["jahl", "asab", "jinni", "bas qil", "yetar", "chidab bolmay", "tinka", "firibgar", "ogri", "aldash", "aldadi", "laʼnat", "lanat",
          "uyat", "sharmanda", "hammasini yopib", "nima qilib", "zor", "qiynab", "bezor", "bo'g'izlab", "bogizlab", "ahmoq", "nahotki",
          "жаҳл", "асаб", "алдаш", "ўғри", "бас", "бешено", "достали", "обманщик", "ворюг", "надоело", "сколько можно", "кошмар"]
TINCH = {
    "uz": "Tinchlaning, o'zingizni bo'sh qo'ying. Sizni tushunaman — bunday holat har kimni asabiylashtiradi. Hammasini qonuniy yo'l bilan hal qilamiz, men yoningizdaman. Endi bemalol, bosqichma-bosqich aytib bering: qayerda, nima sotib oldingiz va qanday muammo bo'ldi?",
    "ru": "Успокойтесь, пожалуйста. Я вас понимаю — такая ситуация любого выведет из себя. Мы решим всё законным путём, я рядом. Теперь спокойно, по порядку расскажите: где и что вы купили и в чём проблема?",
    "en": "Please take a breath and calm down. I understand — anyone would be upset. We will resolve this lawfully, I'm here to help. Now, step by step: where did you buy what, and what went wrong?",
}


def baho(text: str, ovoz: dict | None = None) -> dict:
    t = text or ""
    n = norm(t).replace("'", "")
    ball, sabab = 0.0, []
    hit = [w for w in SOZLAR if w.replace("'", "") in n]
    if hit:
        ball += 0.35 + 0.15 * min(2, len(hit) - 1); sabab.append("so'zlar")
    if t.count("!") >= 2:
        ball += 0.25; sabab.append("undov")
    letters = [c for c in t if c.isalpha()]
    if len(letters) > 12 and sum(c.isupper() for c in letters) / len(letters) > 0.6:
        ball += 0.3; sabab.append("bosh harflar")
    if re.search(r"(\?\s*){3,}", t):
        ball += 0.15
    if ovoz:
        if ovoz.get("rms_db", -60) > -16 or ovoz.get("peak", 0) > 0.97:
            ball += 0.35; sabab.append("baland ovoz")
        if ovoz.get("tezlik", 0) > 3.6:  # so'z/soniya
            ball += 0.15; sabab.append("tez nutq")
    return {"ball": round(min(1, ball), 2), "asabiy": ball >= 0.5, "sabab": sabab}


def tinchlantirilganmi(history: list) -> bool:
    """Oxirgi 4 ta bobo javobida tinchlantirish bo'lganmi — takrorlamaslik uchun."""
    bobo = [m for m in history if m.get("role") == "assistant"][-4:]
    return any(m.get("tinch") or any(m.get("content", "").startswith(v[:20]) for v in TINCH.values()) for m in bobo)
