"""Donishmand AI — iste'molchilar uchun ovozli maslahatchi va murojaatlarni avtomatik yo'naltirish.

Ishga tushirish:  uvicorn main:app --app-dir backend --reload
  /        — iste'molchi mobil ilovasi (PWA)
  /biz     — MChJ kabineti
  /panel   — Raqobat qo'mitasi monitoring paneli
"""
import hashlib
import json
import secrets
import time
import uuid
from pathlib import Path
from urllib.parse import urlencode

import httpx
from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles

import ai
import config
import db
import hissiyot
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
    import lex
    lex.sync_katalog(knowledge.reload)  # rasmiy qonunlar katalogdan avtomatik (fon rejimida) yuklanadi


def dev(req: Request):
    return (req.headers.get("x-device") or "anon")[:64]


def uid(req: Request):
    return (req.headers.get("x-user") or "")[:64] or None


def owner_where(req: Request):
    u = uid(req)
    return ("(user_id=? OR device=?)", (u, dev(req))) if u else ("device=?", (dev(req),))


def public(c: dict) -> dict:
    c = dict(c)
    c.pop("device", None)
    return c


def lk(lang):
    return "uz" if lang in ("uz", "uzc") else lang if lang in ("ru", "en") else "uz"


# ================================================================ umumiy
@app.get("/api/health")
def health():
    return {"ok": True, "llm": llm.enabled(), "ovoz": voice.enabled(), "oneid": bool(config.ONEID_CLIENT_ID),
            "model": json.load(open(config.METRICS_PATH))["trained_at"], "qonunlar": len(knowledge.LAWS)}


@app.get("/api/taxonomy")
def taxonomy():
    return {"organlar": ai.TAX["organlar"], "qisqa": ai.ORGAN_QISQA, "turlar": ai.TUR_NOMI, "tumanlar": list(ai.TAX["tumanlar"])}


@app.get("/api/huquqlar")
def huquqlar():
    return knowledge.KB


@app.post("/api/classify")
def classify(body: dict):
    return ai.classify(body.get("text", ""), body.get("ocr"))


# ================================================================ OneID va tariflar
SINTETIK = {"id": "oneid-demo-1", "fio": "Ismoilov Shohruhmirzo Avaz o'g'li", "tugilgan": "28.04.2005",
            "manzil": "Samarqand viloyati, Ishtixon tumani", "jshshir": "sintetik (namuna)", "manba": "oneid-demo",
            "jinsi": "Erkak", "bandlik": "Talaba", "telefon": "+998 90 000-00-00 (namuna)"}


def muallif_kartasi(user, body):
    """Murojaat muallifi haqida ma'lumot — FAQAT Raqobat qo'mitasi ko'radi; MChJga anonim yuboriladi."""
    u = user or {}
    return {"fio": u.get("fio") or "OneID orqali tasdiqlanmagan", "manzil": u.get("manzil") or "—",
            "jinsi": u.get("jinsi") or "—", "tugilgan": u.get("tugilgan") or "—", "bandlik": u.get("bandlik") or "—",
            "telefon": u.get("telefon") or "—", "qoshimcha_telefon": (body.get("qoshimcha_telefon") or "").strip() or "—",
            "oneid": bool(user), "manba": u.get("manba")}


ANONIM_YASHIR = ("murojaat", "user_id", "muallif", "device")


def anonim(c: dict) -> dict:
    """MChJ uchun: murojaatchining shaxsi ko'rinmaydi. Talabnoma ham ism-familiyasiz qayta tuziladi."""
    c = dict(c)
    for k in ANONIM_YASHIR:
        c.pop(k, None)
    holat_ = c.get("mazmun") or c.get("text", "")
    c["text"] = holat_
    c["talabnoma"] = knowledge.talabnoma({"business": c.get("business"), "tur": c.get("tur"), "holat": holat_, "dalillar": c.get("dalillar") or []},
                                         None, anonim=True)
    c["murojaatchi"] = "Anonim — shaxsiy ma'lumotlar faqat Raqobat qo'mitasida"
    return c


@app.get("/api/auth/oneid/start")
def oneid_start():
    """Haqiqiy OneID (sso.egov.uz) — ONEID_CLIENT_ID sozlangan bo'lsa. Aks holda demo rejim."""
    if not config.ONEID_CLIENT_ID:
        return {"demo": True}
    state = secrets.token_urlsafe(16)
    q = {"response_type": "one_code", "client_id": config.ONEID_CLIENT_ID, "redirect_uri": config.ONEID_REDIRECT,
         "scope": config.ONEID_SCOPE, "state": state}
    return {"url": f"{config.ONEID_URL}?{urlencode(q)}"}


@app.get("/api/auth/oneid/callback")
def oneid_callback(code: str, state: str = ""):
    d = {"grant_type": "one_authorization_code", "client_id": config.ONEID_CLIENT_ID, "client_secret": config.ONEID_SECRET,
         "code": code, "redirect_uri": config.ONEID_REDIRECT}
    tok = httpx.post(config.ONEID_URL, data=d, timeout=30).json()
    info = httpx.post(config.ONEID_URL, data={"grant_type": "one_access_token_identify", "client_id": config.ONEID_CLIENT_ID,
                                              "client_secret": config.ONEID_SECRET, "access_token": tok.get("access_token"),
                                              "scope": config.ONEID_SCOPE}, timeout=30).json()
    fio = " ".join(x for x in (info.get("sur_name"), info.get("first_name"), info.get("mid_name")) if x)
    u = db.user_upsert({"id": "oneid-" + str(info.get("pin") or info.get("user_id")), "fio": fio, "tugilgan": info.get("birth_date", ""),
                        "manzil": info.get("per_adr", ""), "jshshir": info.get("pin", ""), "manba": "oneid"})
    return RedirectResponse(f"/#oneid={u['id']}")


@app.post("/api/auth/oneid/demo")
def oneid_demo():
    return db.user_upsert(dict(SINTETIK))


@app.get("/api/me")
def me(req: Request):
    u = db.user_get(uid(req))
    if not u:
        raise HTTPException(401, "Kirilmagan")
    return dict(u, plan_info=db.PLANS[u["plan"]])


@app.get("/api/plans")
def plans():
    return {"plans": db.PLANS, "narx": db.NARX, "paket": db.QOSHIMCHA_PAKET,
            "izoh": "Murojaat yuborish har doim bepul. Narxlar taxminiy (demo); to'lov — Click/Payme integratsiyasi keyingi bosqichda."}


@app.post("/api/plan")
def set_plan(body: dict, req: Request):
    u = db.user_get(uid(req))
    if not u:
        raise HTTPException(401, "OneID orqali kiring")
    p = body.get("plan")
    if p not in db.PLANS:
        raise HTTPException(400, "Noma'lum tarif")
    with db.con() as c:
        c.execute("UPDATE users SET plan=? WHERE id=?", (p, u["id"]))
    return me(req)


@app.post("/api/kredit/paket")
def buy_pack(req: Request):
    u = db.user_get(uid(req))
    if not u:
        raise HTTPException(401, "OneID orqali kiring")
    with db.con() as c:
        c.execute("UPDATE users SET kredit_sarf=MAX(0, kredit_sarf-?) WHERE id=?", (db.QOSHIMCHA_PAKET["kredit"], u["id"]))
    return me(req)


def need(req, amal, min_plan=None):
    u = db.user_get(uid(req))
    order = ["standart", "pro", "premium"]
    if min_plan:
        if not u:
            raise HTTPException(401, "OneID orqali kiring")
        if order.index(u["plan"]) < order.index(min_plan):
            raise HTTPException(402, f"Bu imkoniyat {db.PLANS[min_plan]['nom']} tarifida")
    if not db.spend(uid(req), amal):
        raise HTTPException(402, "Kredit tugadi — tarifni oshiring yoki qo'shimcha paket oling")
    return u


# ---- suhbatlar tarixi (OneID foydalanuvchisi uchun serverda — istalgan qurilmadan)
def _need_user(req):
    u = uid(req)
    if not u or not db.user_get(u):
        raise HTTPException(401, "OneID orqali kiring")
    return u


@app.get("/api/chats")
def chats_list(req: Request):
    u = _need_user(req)
    with db.con() as c:
        rows = c.execute("SELECT id,title,created,updated,messages FROM chats WHERE user_id=? ORDER BY updated DESC LIMIT 100", (u,)).fetchall()
    return [{"id": r["id"], "title": r["title"], "created": r["created"], "updated": r["updated"], "soni": len(json.loads(r["messages"] or "[]"))} for r in rows]


@app.get("/api/chats/{chat_id}")
def chat_get(chat_id: str, req: Request):
    u = _need_user(req)
    with db.con() as c:
        r = c.execute("SELECT * FROM chats WHERE user_id=? AND id=?", (u, chat_id)).fetchone()
    if not r:
        raise HTTPException(404)
    return {"id": r["id"], "title": r["title"], "created": r["created"], "updated": r["updated"], "messages": json.loads(r["messages"] or "[]")}


@app.put("/api/chats/{chat_id}")
def chat_put(chat_id: str, body: dict, req: Request):
    u = _need_user(req)
    msgs = (body.get("messages") or [])[-80:]
    now = body.get("updated") or time.time() * 1000
    with db.con() as c:
        c.execute("""INSERT INTO chats(id,user_id,title,messages,created,updated) VALUES(?,?,?,?,?,?)
                     ON CONFLICT(user_id,id) DO UPDATE SET title=excluded.title, messages=excluded.messages, updated=excluded.updated""",
                  (chat_id[:40], u, (body.get("title") or "Suhbat")[:80], json.dumps(msgs, ensure_ascii=False), body.get("created") or now, now))
    return {"ok": True}


@app.delete("/api/chats/{chat_id}")
def chat_del(chat_id: str, req: Request):
    u = _need_user(req)
    with db.con() as c:
        c.execute("DELETE FROM chats WHERE user_id=? AND id=?", (u, chat_id))
    return {"ok": True}


# ================================================================ ovoz va suhbat
@app.post("/api/stt")
async def stt(audio: UploadFile = File(...), lang: str = Form("uz")):
    if not voice.enabled():
        raise HTTPException(503, "Ovoz xizmati sozlanmagan")
    data = await audio.read()
    (config.UPLOADS / "oxirgi_ovoz.wav").write_bytes(data)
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
                "bermadi", "aldad", "magazin", "market", "kafe", "oldim", "olgan", "xarid", "ishlama", "nosoz", "sifatsiz", "yaroqsiz",
                "aynig", "qimmat", "narx", "dori", "apteka", "almashtir", "yetkaz", "kuryer", "restoran", "ovqat", "zahar", "sertifikat",
                "сот", "чек", "муддат", "магазин", "продал", "купил", "сломал", "аптек", "дорог", "просроч",
                "shop", "store", "refund", "bought", "broken", "expired", "pharmacy")


def _taklif(q, cl):
    """Haqiqiy shikoyat bo'lsa — chat ostida 'Ariza yuborish' kartasi uchun taklif."""
    mt = cl["mantiqiy"]
    if mt["asos"] != "asosli" or cl["ishonch"] < 0.5:
        return None
    if not any(w in hissiyot.norm(q) for w in SHIKOYAT_SOZ):
        return None
    return {"matn": q, "yo_nalish": cl["yo_nalish"], "tur": cl["tur"], "tur_nomi": cl["tur_nomi"], "jiddiylik": cl["jiddiylik"]}


@app.post("/api/chat")
def chat(body: dict, req: Request):
    hist = body.get("messages") or []
    lang = body.get("lang", "uz")
    rejim = body.get("rejim", "bobo")
    q = next((m["content"] for m in reversed(hist) if m.get("role") == "user"), "")
    # 1) hayajon: faqat kerak bo'lganda avval tinchlantiramiz va qayta so'raymiz
    h = hissiyot.baho(q, body.get("ovoz"))
    if h["asabiy"] and not hissiyot.tinchlantirilganmi(hist):
        return {"javob": hissiyot.TINCH[lk(lang)], "tinch": True, "hissiyot": h, "manbalar": [], "murojaat_taklifi": None}
    need(req, "advokat" if rejim == "advokat" else "chat", "premium" if rejim == "advokat" else None)
    # 2) mantiqiy tekshiruv va ariza taklifi (o'zimizning model)
    tav, mt = None, None
    if len(q) > 12:
        cl = ai.classify(q)
        mt = cl["mantiqiy"]
        tav = _taklif(q, cl)
        if not tav and mt["asos"] != "arzimas":
            # holat oldingi xabarlarda aytilgan bo'lishi mumkin: oxirgi 3 ta xabarni birga tekshiramiz
            prev = [m["content"] for m in hist if m.get("role") == "user"][-3:]
            if len(prev) > 1:
                qq = ". ".join(prev)
                c2 = ai.classify(qq)
                if c2["mantiqiy"]["asos"] == "asosli":
                    tav = _taklif(qq, c2)
    kelishuv = ai.kelishuv_xabari(q) if mt and mt["asos"] == "arzimas" else None
    # 3) qonun manbalari: eski Donishmand kabi — so'rovlarni qayta yozish -> BM25 -> model tanlaydi -> javob
    items = knowledge.search_laws(q, 4)
    if llm.enabled() and knowledge.LAWS and not (mt and mt["asos"] != "asosli"):
        try:
            rw = llm.rewrite(q)
            kod = [k for k in rw.get("kodlar", []) if any(x["fayl"] == k for x in knowledge.LAWS)]
            cands = knowledge.multi_search([q] + rw.get("sorovlar", []), 12, 40)
            if kod:
                cands = knowledge.multi_search([q] + rw.get("sorovlar", []), 10, 20, set(kod)) + [c for c in cands if c["fayl"] not in kod][:20]
            ids = llm.select(q, cands) if cands else []
            arts = knowledge.by_id(ids) or cands[:4]
            r = llm.answer(q, arts, hist, lang) if rejim != "advokat" else None
            if r and (r.get("javob") or "").strip():
                # model ko'rsatgan manbalar + javobga berilgan boshqa moddalar (hech biri tushib qolmasin)
                used = knowledge.by_id(r.get("manbalar") or [])
                used += [a for a in arts if a not in used]
                used = used[:5]
                return {"javob": r["javob"], "manbalar": [knowledge.as_source(x) for x in used] if r.get("topildi", True) else [],
                        "murojaat_taklifi": tav, "mantiqiy": mt, "kelishuv": kelishuv, "hissiyot": h, "rejim": "qonun"}
            if rejim == "advokat":
                items = arts
        except Exception as e:
            print("qonun javobi xato (zaxira yo'lga o'tiladi):", e)
    ctx = knowledge.context(q, items)
    manbalar = [knowledge.as_source(x) for x in items]
    if mt and mt["asos"] != "asosli":
        manbalar = []
    if llm.enabled():
        try:
            jv = llm.chat(hist, lang, ctx, rejim)
            if jv.strip():
                return {"javob": jv, "manbalar": manbalar, "murojaat_taklifi": tav, "mantiqiy": mt, "kelishuv": kelishuv, "hissiyot": h}
            print("chat: LLM bo'sh javob qaytardi — bazadan javob beriladi")
        except Exception as e:
            print("chat xato (bazadan javob beriladi):", e)
    L = lk(lang)
    if mt and mt["asos"] != "asosli":
        javob = mt["izoh"] + {"uz": " Sotuvchiga yuborish uchun muloyim xat tayyorlab qo'ydim.", "ru": " Я подготовил вежливое сообщение продавцу.",
                              "en": " I've prepared a polite note to the seller."}[L] * (mt["asos"] == "arzimas")
    elif items:
        x = manbalar[0]
        javob = (f"{x['nom']}. " if x.get("qisqa", "").endswith("modda") else "") + x["matn"][:450].rsplit(" ", 1)[0] + "… " + {"uz": "Qonuniy asos: ", "ru": "Правовое основание: ", "en": "Legal basis: "}[L] + x["manba"] + "."
    else:
        javob = {"uz": "Savolingizni aniqroq yozing: nima sotib oldingiz va qanday muammo bo'ldi?",
                 "ru": "Уточните вопрос: что вы купили и какая возникла проблема?", "en": "Please clarify: what did you buy and what went wrong?"}[L]
    if tav:
        javob += " " + {"uz": "Xohlasangiz, arizani shu yerning o'zida yuboramiz.", "ru": "Если хотите, отправим заявление прямо здесь.",
                        "en": "If you like, we can file the complaint right here."}[L]
    return {"javob": javob, "manbalar": manbalar, "murojaat_taklifi": tav, "mantiqiy": mt, "kelishuv": kelishuv, "hissiyot": h, "rejim": "baza"}


@app.post("/api/huquqiy-baho")
def huquqiy_baho(body: dict, req: Request):
    """Pro/Premium: arizaga huquqiy baho (Fuqarolik kodeksi va iste'molchi qonunlari asosida)."""
    need(req, "huquqiy_baho", "pro")
    text = body.get("text", "")
    items = knowledge.search_laws(text + " fuqarolik kodeksi shartnoma zarar", 6)
    cl = ai.classify(text, body.get("ocr"))
    if llm.enabled():
        try:
            r = llm.huquqiy_baho(text, body.get("lang", "uz"), knowledge.context(text, items))
            r["manbalar"] = [knowledge.as_source(x) for x in items]
            return r
        except Exception as e:
            print("baho xato:", e)
    return {"asoslilik": {"asosli": "yuqori" if cl["ishonch"] > .8 else "o'rta"}.get(cl["mantiqiy"]["asos"], "past"),
            "xulosa": f"Model bahosi: {cl['tur_nomi']}, yo'naltirish — {', '.join(y['qisqa'] for y in cl['yo_nalish'])}.",
            "qonuniy_asoslar": list(dict.fromkeys(knowledge.as_source(x)["manba"] for x in items))[:3],
            "kerakli_dalillar": ["Chek yoki to'lov tasdig'i", "Tovar/yorliq rasmi", "Sotuvchi bilan yozishma"],
            "tavsiya": "Avval sotuvchiga talabnoma yuboring; javob bo'lmasa, vakolatli organga ariza.", "manbalar": [knowledge.as_source(x) for x in items], "rejim": "baza"}


# ================================================================ hujjat / rasm (dalillar)
@app.post("/api/ocr")
async def ocr(file: UploadFile = File(...)):
    data = await file.read()
    if len(data) > 8 * 1024 * 1024:
        raise HTTPException(413, "Fayl 8 MB dan katta")
    ext = Path(file.filename or "").suffix.lower() or (".pdf" if file.content_type == "application/pdf" else ".jpg")
    name = f"{uuid.uuid4().hex}{ext}"
    (config.UPLOADS / name).write_bytes(data)
    dalil = {"fayl": name, "nom": file.filename, "sha256": hashlib.sha256(data).hexdigest(), "hajm": len(data), "vaqt": time.time(),
             "turi": file.content_type}
    res = {"ok": False, "sabab": "llm_yoq"}
    if llm.enabled():
        try:
            res = llm.ocr(data, file.content_type or "image/jpeg")
        except Exception as e:
            res = {"ok": False, "sabab": str(e)[:200]}
    return {"fayl": name, "dalil": dalil, "ocr": res}


@app.post("/api/ocr/manual")
def ocr_manual(body: dict):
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
def _docs(text, res, b, dalillar, user):
    c = {"text": text, "holat": knowledge.holat(text), "tur": res["tur"], "tur_nomi": res["tur_nomi"], "jiddiylik": res["jiddiylik"], "business": b, "dalillar": dalillar}
    organ = res["organ"]
    return knowledge.talabnoma(c, user), knowledge.murojaat(c, user, ai.TAX["organlar"][organ], db.boshqarma(organ))


@app.post("/api/complaints/preview")
def preview(body: dict, req: Request):
    text = body.get("text", "")
    res = ai.classify(text, body.get("ocr"))
    b = db.BIZ_BY_ID.get(body.get("business_id"))
    user = db.user_get(uid(req))
    tal, mur = _docs(text, res, b, body.get("dalillar") or [], user)
    return {"ai": res, "soha": (b or {}).get("soha") or ai.soha_taxmin(text), "talabnoma": tal, "murojaat": mur,
            "kelishuv": ai.kelishuv_xabari(text, (b or {}).get("nom", "")) if res["mantiqiy"]["asos"] == "arzimas" else None,
            "user": user, "boshqarma": db.boshqarma(res["organ"]), "organ_nomi": ai.TAX["organlar"][res["organ"]]}


@app.post("/api/complaints")
def create(body: dict, req: Request):
    text = (body.get("text") or "").strip()
    if len(text) < 5:
        raise HTTPException(400, "Muammoni yozing yoki ayting")
    res = ai.classify(text, body.get("ocr"))
    if res["mantiqiy"]["asos"] != "asosli" and not body.get("tasdiq"):
        raise HTTPException(422, res["mantiqiy"]["izoh"])
    user = db.user_get(uid(req))
    b = db.BIZ_BY_ID.get(body.get("business_id"))
    dalillar = body.get("dalillar") or []
    tal, mur = _docs(text, res, b, dalillar, user)
    mazmun = knowledge.holat(text)
    now = time.time()
    events = db.ev([], "yuborildi", "Ariza ilova orqali yuborildi" + (" (OneID tasdig'i bilan)" if user else ""), now)
    if dalillar:
        db.ev(events, "dalil", f"{len(dalillar)} ta dalil saqlandi (SHA-256 bilan muhrlandi)", now + .5)
    db.ev(events, "boshqarmada", f"{ai.TAX['organlar']['RAQOBAT']} — {config.HUDUDIY_BOSHQARMA} qabul qildi", now + 1)
    db.ev(events, "organda", "Yo'naltirildi: " + ", ".join(y["qisqa"] for y in res["yo_nalish"]) + (f" · {b['nom']}ga xabar yuborildi" if b else ""), now + 2)
    tashqi = [y["qisqa"] for y in res["yo_nalish"] if y["organ"] != "RAQOBAT"]
    if tashqi:
        db.ev(events, "xabar", f"Sizga xabar: ariza vakolatli organga ({', '.join(tashqi)}) yuborildi — O'RQ-445, 25-modda (5 kunlik muddat)", now + 3)
    with db.con() as c:
        cid = db.insert(c, {"created": now, "device": dev(req), "user_id": user and user["id"], "lang": body.get("lang", "uz"), "text": text,
                            "tur": res["tur"], "organ": res["organ"], "organlar": res["organlar"],
                            "soha": (b or {}).get("soha") or ai.soha_taxmin(text), "jiddiylik": res["jiddiylik"],
                            "ishonch": res["ishonch"], "ai": res, "business_id": b and b["id"], "tuman": (b or {}).get("tuman"),
                            "lat": body.get("lat") or (b or {}).get("lat"), "lng": body.get("lng") or (b or {}).get("lng"),
                            "ocr": body.get("ocr"), "files": [d["fayl"] for d in dalillar], "dalillar": dalillar,
                            "talabnoma": body.get("talabnoma") or tal, "murojaat": body.get("murojaat") or mur,
                            "organ_nomi": ai.TAX["organlar"][res["organ"]], "boshqarma": db.boshqarma(res["organ"]),
                            "status": "organda", "events": events, "deadline": now + config.BIZ_JAVOB_SOAT * 3600,
                            "yonaltirish_muddati": now + 5 * 86400, "yonaltirildi_at": now + 2, "korib_muddati": now + 15 * 86400,
                            "muallif": muallif_kartasi(user, body), "mazmun": mazmun, "tashkilotga_at": now + 1})
    return public(db.get(cid))


@app.get("/api/my")
def my(req: Request):
    w, a = owner_where(req)
    return [public(c) for c in db.query(w, a, 100)]


def _own(cid, req):
    c = db.get(cid)
    u = uid(req)
    if not c or not (c["device"] == dev(req) or (u and c.get("user_id") == u) or c["device"] == "demo"):
        raise HTTPException(404)
    return c


@app.get("/api/complaints/{cid}")
def one(cid: int, req: Request):
    return public(_own(cid, req))


@app.post("/api/complaints/{cid}/baho")
def rate(cid: int, body: dict, req: Request):
    """Hal bo'lgan murojaatni iste'molchi baholaydi — baho sotuvchi reytingiga ta'sir qiladi."""
    c = _own(cid, req)
    if c["status"] not in ("mchj_javob", "hal_qilindi"):
        raise HTTPException(400, "Baholash murojaatga javob berilgandan keyin")
    ball = int(body.get("ball", 0))
    if not 1 <= ball <= 5:
        raise HTTPException(400, "1 dan 5 gacha")
    events = c["events"] or []
    db.ev(events, "hal_qilindi" if body.get("yopish", True) else c["status"], f"Iste'molchi bahosi: {ball}/5")
    db.update(cid, baho=ball, baho_izoh=(body.get("izoh") or "")[:500], baho_at=time.time(), events=events,
              status="hal_qilindi" if body.get("yopish", True) else c["status"])
    return public(db.get(cid))


# ================================================================ Narx tafovuti (dori-darmon)
import narx  # noqa: E402


@app.get("/api/narx/kategoriyalar")
def narx_cats():
    return {"kategoriyalar": narx.KATEGORIYALAR, "dori_soni": len(narx.DORI)}


@app.get("/api/narx/dori")
def narx_search(q: str):
    return narx.search(q, 8)


def _narx_result(items, business_id, req, ocr_info=None):
    res = [narx.check_item(it) for it in items]
    osh = [r for r in res if r["holat"] == "oshirilgan"]
    b = db.BIZ_BY_ID.get(business_id) if business_id else None
    with db.con() as c:
        narx.save(c, res, business_id, dev(req), uid(req))
    jami = round(sum(r["jami_farq"] for r in osh), 2)
    taklif = None
    if osh:
        sm = lambda v: f"{v:,.0f}".replace(",", " ")
        qatorlar = "; ".join(f"{r['ref']['marka']} ({r['ref']['qadoq'][:60]}) — {sm(r['tolangan'])} so'm, referent narx {sm(r['referent'])} so'm (+{r['foiz']}%)" for r in osh)
        taklif = {"matn": f"{b['nom'] + ' dorixonasida' if b else 'Dorixonada'} dori vositalari referent narxdan qimmat sotildi: {qatorlar}. "
                          f"Jami ortiqcha to'lov: {sm(jami)} so'm. Kassadagi narx belgilangan referent chakana narxdan yuqori.",
                  "yo_nalish": [{"organ": "RAQOBAT", "nomi": ai.TAX["organlar"]["RAQOBAT"], "qisqa": ai.ORGAN_QISQA["RAQOBAT"], "sabab": "Narx farqi"}],
                  "tur": "narx_farqi", "tur_nomi": "Narx farqi", "jiddiylik": "yuqori" if any(r["foiz"] > 20 for r in osh) else "o'rta"}
    return {"natijalar": res, "oshirilgan": len(osh), "jami_ortiqcha": jami, "chek": ocr_info, "business": b, "murojaat_taklifi": taklif}


@app.post("/api/narx/tekshir")
def narx_check(body: dict, req: Request):
    return _narx_result(body.get("items") or [], body.get("business_id"), req)


@app.post("/api/narx/chek")
async def narx_receipt(req: Request, file: UploadFile = File(...), business_id: int = Form(0)):
    data = await file.read()
    try:
        info = narx.ocr_chek(data, file.content_type or "image/jpeg")
    except Exception as e:
        raise HTTPException(502, f"Chekni o'qib bo'lmadi: {str(e)[:200]}")
    if info is None:
        raise HTTPException(503, "Chekni avtomatik o'qish uchun AI kaliti kerak — dorini qo'lda kiriting")
    return _narx_result(info.get("qatorlar") or [], business_id or None, req, info)


@app.get("/api/panel/narx")
def panel_narx():
    with db.con() as c:
        rows = c.execute("""SELECT business_id, COUNT(*) n, ROUND(AVG(foiz),1) foiz, ROUND(SUM(farq*soni)) summa, MAX(created) oxirgi
                            FROM narx_tekshiruv GROUP BY business_id ORDER BY n DESC""").fetchall()
        last = c.execute("SELECT * FROM narx_tekshiruv ORDER BY created DESC LIMIT 40").fetchall()
    out = [dict(dict(r), business=db.BIZ_BY_ID.get(r["business_id"])) for r in rows]
    return {"dorixonalar": out, "oxirgilar": [dict(dict(r), business=db.BIZ_BY_ID.get(r["business_id"])) for r in last],
            "kategoriyalar": narx.KATEGORIYALAR, "dori_soni": len(narx.DORI)}


# ================================================================ MChJ kabineti
@app.get("/api/biz/{bid}/inbox")
def biz_inbox(bid: int):
    if bid not in db.BIZ_BY_ID:
        raise HTTPException(404)
    items = []
    for c in db.query("business_id=?", (bid,), 200):
        items.append(anonim(c))  # shaxsiy ma'lumot sotuvchiga ko'rsatilmaydi — anonimlik Raqobat qo'mitasi orqali
    return {"business": db.BIZ_BY_ID[bid], "items": items, "reyting": db.reputation_table()[bid], "javob_soat": config.BIZ_JAVOB_SOAT}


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
    return anonim(db.get(cid))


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
            "baho": one_("SELECT ROUND(AVG(baho),2) FROM complaints WHERE baho IS NOT NULL"),
            "organ": dict(c.execute("SELECT organ, COUNT(*) FROM complaints GROUP BY organ").fetchall()),
            "tur": dict(c.execute("SELECT tur, COUNT(*) FROM complaints GROUP BY tur").fetchall()),
            "tuman": dict(c.execute("SELECT tuman, COUNT(*) FROM complaints WHERE tuman IS NOT NULL GROUP BY tuman").fetchall()),
            "kunlik": [one_("SELECT COUNT(*) FROM complaints WHERE created>=? AND created<?", now - (i + 1) * 86400, now - i * 86400) for i in range(13, -1, -1)],
            "m28_otgan": one_("SELECT COUNT(*) FROM complaints WHERE korib_muddati<? AND status NOT IN ('hal_qilindi')", now),
        }
        m = {"muddatida": 0, "kechikkan": 0, "kutilmoqda": 0}
        for r in c.execute("SELECT yonaltirish_muddati d, yonaltirildi_at f FROM complaints WHERE yonaltirish_muddati IS NOT NULL"):
            if r["f"]:
                m["muddatida" if r["f"] <= r["d"] else "kechikkan"] += 1
            else:
                m["kechikkan" if now > r["d"] else "kutilmoqda"] += 1
    res["m25"] = m
    res["ogohlantirish"] = len(db.alerts())
    rep = db.reputation_table()
    res["reyting"] = {k: sum(1 for v in rep.values() if v["rang"] == k) for k in ("yashil", "sariq", "qizil")}
    return res


@app.get("/api/panel/map")
def panel_map():
    rep, risk = db.reputation_table(), db.risk_table()
    return [dict(b, **rep[b["id"]], soni_24=risk[b["id"]]["soni_24"]) for b in db.BIZ]


@app.get("/api/panel/alerts")
def panel_alerts():
    return db.alerts()


@app.get("/api/panel/model")
def panel_model():
    return json.load(open(config.METRICS_PATH, encoding="utf-8"))


@app.post("/api/panel/decision/{cid}")
def decision(cid: int, body: dict):
    c = db.get(cid)
    if not c:
        raise HTTPException(404)
    organ = body.get("organ") or c["organ"]
    amal = "tasdiqlandi" if organ == c["organ"] else "o'zgartirildi"
    events = c["events"] or []
    db.ev(events, "organda", f"Inspektor AI tavsiyasini {amal}: {ai.ORGAN_QISQA.get(organ, organ)}")
    upd = {"organ": organ, "decision": {"amal": amal, "ai_organ": c["organ"], "organ": organ, "t": time.time(), "izoh": body.get("izoh", "")},
           "events": events, "organ_nomi": ai.TAX["organlar"][organ], "boshqarma": db.boshqarma(organ)}
    if body.get("yopish"):
        db.ev(events, "hal_qilindi", body.get("izoh") or "Murojaat ko'rib chiqildi va yopildi")
        upd["status"] = "hal_qilindi"
    db.update(cid, **upd)
    return db.get(cid)


# ---- qonunlar bazasi (jamoa rasmiy matnlarni yuklaydi)
@app.get("/api/panel/qonunlar")
def laws_list():
    import lex
    return {"fayllar": knowledge.laws_summary(), "katalog": knowledge.catalog(), "holat": lex.HOLAT, "qisqa_bayonlar": [{"id": x["id"], "manba": x["manba"]} for x in knowledge.KB.get("qonunlar", [])]}


@app.post("/api/panel/qonunlar")
async def laws_upload(file: UploadFile = File(...)):
    import lex
    ext = Path(file.filename or "").suffix.lower()
    if ext not in (".txt", ".docx", ".pdf"):
        raise HTTPException(400, ".txt, .docx yoki .pdf")
    p = config.UPLOADS / ("qonun_" + uuid.uuid4().hex + ext)
    p.write_bytes(await file.read())
    title, arts = knowledge.parse_file(p)
    p.unlink(missing_ok=True)
    if not arts:
        raise HTTPException(422, "Moddalar topilmadi — matnda «1-modda. …» ko'rinishidagi sarlavhalar bo'lishi kerak")
    short = lex.slug(Path(file.filename).stem)
    knowledge.save_doc(short, title, "", arts)
    knowledge.reload()
    return {"qonun": title, "moddalar": len(arts), "fayllar": knowledge.laws_summary()}


@app.post("/api/panel/qonunlar/lex")
def laws_from_lex(body: dict):
    """lex.uz havolasi -> avtomatik yuklash va moddalarga ajratish."""
    import lex
    url = (body.get("url") or "").strip()
    if "lex.uz" not in url:
        raise HTTPException(400, "lex.uz havolasini kiriting")
    try:
        r = lex.fetch_save(url, (body.get("short") or "").strip().upper())
    except Exception as e:
        raise HTTPException(502, str(e)[:300])
    knowledge.reload()
    return dict(r, fayllar=knowledge.laws_summary())


@app.delete("/api/panel/qonunlar/{short}")
def laws_delete(short: str):
    knowledge.delete_doc(short)
    knowledge.reload()
    return {"fayllar": knowledge.laws_summary()}


@app.get("/api/panel/qonun-sinov")
def law_test(q: str):
    return [knowledge.as_source(x) for x in knowledge.search_laws(q, 4)]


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