"""Donishmand AI — iste'molchilar uchun ovozli maslahatchi va murojaatlarni avtomatik yo'naltirish.

Ishga tushirish:  uvicorn main:app --app-dir backend --reload
  /        — iste'molchi mobil ilovasi (PWA)
  /biz     — MChJ kabineti
  /panel   — Raqobat qo'mitasi monitoring paneli
"""
import json
import time
import uuid
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles

import ai
import config
import db
import knowledge
import llm
import voice
from textnorm import cyr2lat

app = FastAPI(title="Donishmand AI — iste'molchi himoyasi")
FRONT = config.ROOT / "frontend"


@app.on_event("startup")
def _startup():
    ai.ensure_model()
    db.init()


def dev(req: Request):
    return (req.headers.get("x-device") or "anon")[:64]


def public(c: dict) -> dict:
    c = dict(c)
    c.pop("device", None)
    return c


# ================================================================ umumiy
@app.get("/api/health")
def health():
    return {"ok": True, "llm": llm.enabled(), "ovoz": voice.enabled(), "model": json.load(open(config.METRICS_PATH))["trained_at"]}


@app.get("/api/taxonomy")
def taxonomy():
    return {"organlar": ai.TAX["organlar"], "turlar": ai.TUR_NOMI, "tumanlar": list(ai.TAX["tumanlar"])}


@app.get("/api/huquqlar")
def huquqlar():
    return knowledge.KB


@app.post("/api/classify")
def classify(body: dict):
    return ai.classify(body.get("text", ""), body.get("ocr"))


# ================================================================ ovoz va suhbat
@app.post("/api/stt")
async def stt(audio: UploadFile = File(...), lang: str = Form("uz")):
    if not voice.enabled():
        raise HTTPException(503, "Ovoz xizmati sozlanmagan")
    data = await audio.read()
    (config.UPLOADS / "oxirgi_ovoz.wav").write_bytes(data)  # tekshirish uchun: data/uploads/oxirgi_ovoz.wav
    try:
        return {"text": voice.stt(data, audio.filename, audio.content_type, lang)}
    except Exception as e:
        raise HTTPException(502, f"Ovozni tanib bo'lmadi: {e}")


@app.post("/api/tts")
def tts(body: dict):
    if not voice.enabled():
        raise HTTPException(503, "Ovoz xizmati sozlanmagan")
    text, lang = body.get("text", ""), body.get("lang", "uz")
    if lang == "uzc":
        text = cyr2lat(text)
    try:
        return Response(voice.tts(text, lang), media_type="audio/wav")
    except Exception as e:
        raise HTTPException(502, str(e))


SHIKOYAT_SOZ = ("sot", "do'kon", "dokon", "chek", "muddat", "pul", "kafolat", "reklama", "taroz", "buyurtma", "qaytar", "buzil", "olmadi",
                "bermadi", "aldad", "magazin", "market", "kafe", "сот", "чек", "муддат", "магазин", "продал", "чек", "shop", "store", "refund")


@app.post("/api/chat")
def chat(body: dict):
    hist = body.get("messages") or []
    lang = body.get("lang", "uz")
    q = next((m["content"] for m in reversed(hist) if m.get("role") == "user"), "")
    items = knowledge.search(q, 3)
    ctx = knowledge.context(q, items)
    manbalar = [{"id": x["id"], "nom": x["uz"][0], "manba": x["manba"], "url": x.get("url"),
                 "qisqa": "O'RQ-445, 25-modda" if x["id"] == "q25" else "Iste'molchilar huquqlarini himoya qilish to'g'risidagi Qonun"} for x in items]
    # muammo bo'yicha ariza yuborish taklifi — o'zimizning model aniqlaydi
    tav = None
    cl = ai.classify(q) if len(q) > 12 else None
    if cl and cl["ishonch"] >= 0.6 and any(w in q.lower() for w in SHIKOYAT_SOZ):
        tav = {"matn": q, "yo_nalish": cl["yo_nalish"], "tur": cl["tur"], "tur_nomi": cl["tur_nomi"], "jiddiylik": cl["jiddiylik"]}
    if llm.enabled():
        try:
            return {"javob": llm.chat(hist, lang, ctx), "manbalar": manbalar, "murojaat_taklifi": tav}
        except Exception as e:
            print("chat xato:", e)
    lk = "uz" if lang in ("uz", "uzc") else lang
    if items:
        x = items[0]
        javob = x[lk][1] + " " + {"uz": "Qonuniy asos: ", "ru": "Правовое основание: ", "en": "Legal basis: "}[lk] + x["manba"] + "."
    else:
        javob = {"uz": "Savolingizni aniqroq yozing: nima sotib oldingiz va qanday muammo bo'ldi?",
                 "ru": "Уточните вопрос: что вы купили и какая возникла проблема?", "en": "Please clarify: what did you buy and what went wrong?"}[lk]
    if tav:
        javob += " " + {"uz": "Xohlasangiz, arizani shu yerning o'zida yuboramiz.", "ru": "Если хотите, отправим заявление прямо здесь.",
                        "en": "If you like, we can file the complaint right here."}[lk]
    return {"javob": javob, "manbalar": manbalar, "murojaat_taklifi": tav, "rejim": "baza"}


# ================================================================ hujjat / rasm
@app.post("/api/ocr")
async def ocr(file: UploadFile = File(...)):
    data = await file.read()
    if len(data) > 8 * 1024 * 1024:
        raise HTTPException(413, "Fayl 8 MB dan katta")
    ext = Path(file.filename or "").suffix.lower() or (".pdf" if file.content_type == "application/pdf" else ".jpg")
    name = f"{uuid.uuid4().hex}{ext}"
    (config.UPLOADS / name).write_bytes(data)
    res = {"ok": False, "sabab": "llm_yoq"}
    if llm.enabled():
        try:
            res = llm.ocr(data, file.content_type or "image/jpeg")
        except Exception as e:
            res = {"ok": False, "sabab": str(e)[:200]}
    return {"fayl": name, "ocr": res}


@app.post("/api/ocr/manual")
def ocr_manual(body: dict):
    """LLM bo'lmasa yoki o'qilmasa — foydalanuvchi sanani o'zi kiritadi, hisobni kod qiladi."""
    return llm.enrich({"turi": body.get("turi", "yorliq"), "yaroqlilik_muddati": body.get("yaroqlilik_muddati"),
                       "fiskal": body.get("fiskal"), "ok": True, "qolda": True})


@app.get("/api/uploads/{name}")
def upload(name: str):
    p = config.UPLOADS / Path(name).name
    if not p.exists():
        raise HTTPException(404)
    return FileResponse(p)


# ================================================================ joylashuv
@app.get("/api/businesses/near")
def near(lat: float, lng: float, soha: str | None = None):
    return db.nearest(lat, lng, 6, soha)


@app.get("/api/businesses")
def businesses():
    return db.BIZ


# ================================================================ murojaat (iste'molchi)
@app.post("/api/complaints/preview")
def preview(body: dict):
    text = body.get("text", "")
    res = ai.classify(text, body.get("ocr"))
    b = db.BIZ_BY_ID.get(body.get("business_id"))
    c = {"text": text, "tur": res["tur"], "business": b, "files": body.get("files") or []}
    return {"ai": res, "soha": (b or {}).get("soha") or ai.soha_taxmin(text), "talabnoma": knowledge.talabnoma(c, body.get("ism", ""))}


@app.post("/api/complaints")
def create(body: dict, req: Request):
    text = (body.get("text") or "").strip()
    if len(text) < 5:
        raise HTTPException(400, "Muammoni yozing yoki ayting")
    res = ai.classify(text, body.get("ocr"))
    b = db.BIZ_BY_ID.get(body.get("business_id"))
    now = time.time()
    events = db.ev([], "yuborildi", "Murojaat ilova orqali yuborildi", now)
    db.ev(events, "boshqarmada", config.HUDUDIY_BOSHQARMA + " qabul qildi", now + 1)
    db.ev(events, "organda", "Yo'naltirildi: " + ", ".join(y["qisqa"] for y in res["yo_nalish"]) + (f" · {b['nom']}ga xabar yuborildi" if b else ""), now + 2)
    tashqi = [y["qisqa"] for y in res["yo_nalish"] if y["organ"] != "RAQOBAT"]
    if tashqi:
        db.ev(events, "xabar", f"Sizga xabar: murojaat vakolatli organga ({', '.join(tashqi)}) yuborildi — O'RQ-445, 25-modda (5 kunlik muddat)", now + 3)
    with db.con() as c:
        cid = db.insert(c, {"created": now, "device": dev(req), "lang": body.get("lang", "uz"), "text": text, "tur": res["tur"],
                            "organ": res["organ"], "organlar": res["organlar"],
                            "soha": (b or {}).get("soha") or ai.soha_taxmin(text), "jiddiylik": res["jiddiylik"],
                            "ishonch": res["ishonch"], "ai": res, "business_id": b and b["id"], "tuman": (b or {}).get("tuman"),
                            "lat": body.get("lat") or (b or {}).get("lat"), "lng": body.get("lng") or (b or {}).get("lng"),
                            "ocr": body.get("ocr"), "files": body.get("files") or [], "talabnoma": body.get("talabnoma"),
                            "status": "organda", "events": events, "deadline": now + config.BIZ_JAVOB_SOAT * 3600,
                            "yonaltirish_muddati": now + 5 * 86400, "yonaltirildi_at": now + 2})
    return public(db.get(cid))


@app.get("/api/my")
def my(req: Request):
    return [public(c) for c in db.query("device=?", (dev(req),), 100)]


@app.get("/api/complaints/{cid}")
def one(cid: int, req: Request):
    c = db.get(cid)
    if not c or (c["device"] != dev(req) and c["device"] != "demo"):
        raise HTTPException(404)
    return public(c)


# ================================================================ MChJ kabineti
@app.get("/api/biz/{bid}/inbox")
def biz_inbox(bid: int):
    if bid not in db.BIZ_BY_ID:
        raise HTTPException(404)
    items = [public(c) for c in db.query("business_id=?", (bid,), 200)]
    return {"business": db.BIZ_BY_ID[bid], "items": items, "risk": db.risk_table()[bid], "javob_soat": config.BIZ_JAVOB_SOAT}


@app.post("/api/biz/{bid}/reply/{cid}")
def biz_reply(bid: int, cid: int, body: dict):
    c = db.get(cid)
    if not c or c["business_id"] != bid:
        raise HTTPException(404)
    txt = (body.get("text") or "").strip()
    if not txt:
        raise HTTPException(400, "Javob matni bo'sh")
    events = c["events"] or []
    db.ev(events, "mchj_javob", txt)
    db.update(cid, biz_reply=txt, biz_reply_at=time.time(), status="mchj_javob", events=events)
    return public(db.get(cid))


# ================================================================ Qo'mita paneli
@app.get("/api/panel/complaints")
def panel_list(organ: str = "", tur: str = "", jiddiylik: str = "", tuman: str = "", status: str = "", q: str = "", business_id: int = 0, limit: int = 200):
    w, a = ["1=1"], []
    if business_id:
        w.append("business_id=?"); a.append(business_id)
    for k, v in (("organ", organ), ("tur", tur), ("jiddiylik", jiddiylik), ("tuman", tuman), ("status", status)):
        if v:
            w.append(f"{k}=?"); a.append(v)
    if q:
        w.append("text LIKE ?"); a.append(f"%{q}%")
    return db.query(" AND ".join(w), tuple(a), min(limit, 500))


@app.get("/api/panel/stats")
def panel_stats():
    now = time.time()
    with db.con() as c:
        def one_(sql, *a):
            return c.execute(sql, a).fetchone()[0]
        res = {
            "jami": one_("SELECT COUNT(*) FROM complaints"),
            "bugun": one_("SELECT COUNT(*) FROM complaints WHERE created>=?", now - 86400),
            "hal": one_("SELECT COUNT(*) FROM complaints WHERE status IN ('hal_qilindi','mchj_javob')"),
            "yuqori": one_("SELECT COUNT(*) FROM complaints WHERE jiddiylik='yuqori' AND status NOT IN ('hal_qilindi')"),
            "organ": dict(c.execute("SELECT organ, COUNT(*) FROM complaints GROUP BY organ").fetchall()),
            "tur": dict(c.execute("SELECT tur, COUNT(*) FROM complaints GROUP BY tur").fetchall()),
            "tuman": dict(c.execute("SELECT tuman, COUNT(*) FROM complaints WHERE tuman IS NOT NULL GROUP BY tuman").fetchall()),
            "kunlik": [one_("SELECT COUNT(*) FROM complaints WHERE created>=? AND created<?", now - (i + 1) * 86400, now - i * 86400) for i in range(13, -1, -1)],
        }
    res["ogohlantirish"] = len(db.alerts())
    # O'RQ-445, 25-modda: vakolatli organga 5 kunlik muddatda yuborish nazorati
    m = {"muddatida": 0, "kechikkan": 0, "kutilmoqda": 0}
    with db.con() as c:
        for r in c.execute("SELECT yonaltirish_muddati d, yonaltirildi_at f FROM complaints WHERE yonaltirish_muddati IS NOT NULL"):
            if r["f"]:
                m["muddatida" if r["f"] <= r["d"] else "kechikkan"] += 1
            else:
                m["kechikkan" if now > r["d"] else "kutilmoqda"] += 1
    res["m25"] = m
    return res


@app.get("/api/panel/map")
def panel_map():
    rt = db.risk_table()
    return [dict(b, **rt[b["id"]]) for b in db.BIZ]


@app.get("/api/panel/alerts")
def panel_alerts():
    return db.alerts()


@app.get("/api/panel/model")
def panel_model():
    return json.load(open(config.METRICS_PATH, encoding="utf-8"))


@app.post("/api/panel/decision/{cid}")
def decision(cid: int, body: dict):
    """Inspektor AI tavsiyasini tasdiqlaydi yoki organni o'zgartiradi (inson nazorati)."""
    c = db.get(cid)
    if not c:
        raise HTTPException(404)
    organ = body.get("organ") or c["organ"]
    amal = "tasdiqlandi" if organ == c["organ"] else "o'zgartirildi"
    events = c["events"] or []
    db.ev(events, "organda", f"Inspektor AI tavsiyasini {amal}: {ai.ORGAN_QISQA.get(organ, organ)}")
    upd = {"organ": organ, "decision": {"amal": amal, "ai_organ": c["organ"], "organ": organ, "t": time.time(), "izoh": body.get("izoh", "")},
           "events": events}
    if body.get("yopish"):
        db.ev(events, "hal_qilindi", body.get("izoh") or "Murojaat ko'rib chiqildi va yopildi")
        upd["status"] = "hal_qilindi"
    db.update(cid, **upd)
    return db.get(cid)


# ================================================================ frontend
@app.get("/biz")
def biz_page():
    return FileResponse(FRONT / "biz.html")


@app.get("/panel")
def panel_page():
    return FileResponse(FRONT / "panel.html")


app.mount("/", StaticFiles(directory=FRONT, html=True), name="front")


@app.exception_handler(500)
async def err(req, exc):
    return JSONResponse({"detail": "Ichki xato"}, status_code=500)
