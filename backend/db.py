"""SQLite ombori: murojaatlar, MChJlar, voqealar; xavf balli va ogohlantirishlar."""
import csv
import json
import math
import random
import sqlite3
import time
from datetime import datetime, timedelta

import config

BIZ = []          # data/businesses.json
BIZ_BY_ID = {}

SCHEMA = """
CREATE TABLE IF NOT EXISTS complaints(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  code TEXT, created REAL, device TEXT, lang TEXT,
  text TEXT, tur TEXT, organ TEXT, organlar TEXT, soha TEXT, jiddiylik TEXT, ishonch REAL, ai TEXT,
  business_id INTEGER, tuman TEXT, lat REAL, lng REAL,
  ocr TEXT, files TEXT, talabnoma TEXT,
  status TEXT, events TEXT, deadline REAL,
  biz_reply TEXT, biz_reply_at REAL, decision TEXT, demo INTEGER DEFAULT 0,
  yonaltirish_muddati REAL, yonaltirildi_at REAL
);
CREATE TABLE IF NOT EXISTS chats(
  id TEXT, user_id TEXT, title TEXT, messages TEXT, created REAL, updated REAL, PRIMARY KEY(user_id, id)
);
CREATE TABLE IF NOT EXISTS users(
  id TEXT PRIMARY KEY, fio TEXT, tugilgan TEXT, manzil TEXT, jshshir TEXT, manba TEXT,
  plan TEXT DEFAULT 'standart', kredit_sarf INTEGER DEFAULT 0, davr TEXT, created REAL
);
CREATE INDEX IF NOT EXISTS ix_c_biz ON complaints(business_id);
CREATE INDEX IF NOT EXISTS ix_c_dev ON complaints(device);
"""

STATUS = ["yuborildi", "boshqarmada", "organda", "mchj_javob", "hal_qilindi", "rad_etildi"]  # "xabar" — faqat voqea turi


def con():
    c = sqlite3.connect(config.DB_PATH)
    c.row_factory = sqlite3.Row
    return c


def init():
    global BIZ, BIZ_BY_ID
    config.DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    config.UPLOADS.mkdir(parents=True, exist_ok=True)
    BIZ = json.load(open(config.DATA / "businesses.json", encoding="utf-8"))
    BIZ_BY_ID = {b["id"]: b for b in BIZ}
    with con() as c:
        c.executescript(SCHEMA)
        cols = {r[1] for r in c.execute("PRAGMA table_info(complaints)")}
        for col, typ in (("yonaltirish_muddati", "REAL"), ("yonaltirildi_at", "REAL"), ("user_id", "TEXT"), ("dalillar", "TEXT"),
                         ("murojaat", "TEXT"), ("baho", "INTEGER"), ("baho_izoh", "TEXT"), ("baho_at", "REAL"), ("korib_muddati", "REAL"),
                         ("organ_nomi", "TEXT"), ("boshqarma", "TEXT"), ("muallif", "TEXT"), ("mazmun", "TEXT"), ("tashkilotga_at", "REAL")):
            if col not in cols:
                c.execute(f"ALTER TABLE complaints ADD COLUMN {col} {typ}")
        ucols = {r[1] for r in c.execute("PRAGMA table_info(users)")}
        for col in ("jinsi", "bandlik", "telefon"):
            if col not in ucols:
                c.execute(f"ALTER TABLE users ADD COLUMN {col} TEXT")
        import narx
        c.execute(narx.SCHEMA)
        if c.execute("SELECT COUNT(*) FROM complaints").fetchone()[0] == 0:
            seed(c)
        if c.execute("SELECT COUNT(*) FROM narx_tekshiruv").fetchone()[0] == 0:
            narx.seed(c, BIZ, random.Random(11))


def row2dict(r):
    d = dict(r)
    for k in ("organlar", "ai", "ocr", "files", "events", "decision", "dalillar", "muallif"):
        if d.get(k):
            d[k] = json.loads(d[k])
    d["business"] = BIZ_BY_ID.get(d.get("business_id"))
    return d


def ev(events, status, matn, t=None):
    events.append({"status": status, "matn": matn, "t": t or time.time()})
    return events


def insert(c, d):
    cols = list(d)
    vals = [json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else v for v in d.values()]
    cur = c.execute(f"INSERT INTO complaints({','.join(cols)}) VALUES({','.join('?' * len(cols))})", vals)
    cid = cur.lastrowid
    if not d.get("code"):
        c.execute("UPDATE complaints SET code=? WHERE id=?", (kod(cid, d.get("created")), cid))
    return cid


def kod(cid, created=None):
    """Murojaat tartib raqami — ilovada, panelda va varaqada bir xil: 40428-ai/26 (ai — Donishmand AI orqali)."""
    yil = time.strftime("%y", time.localtime(created or time.time()))
    return f"{40000 + cid}-ai/{yil}"


def get(cid):
    with con() as c:
        r = c.execute("SELECT * FROM complaints WHERE id=?", (cid,)).fetchone()
    return row2dict(r) if r else None


def update(cid, **kw):
    sets = ", ".join(f"{k}=?" for k in kw)
    vals = [json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else v for v in kw.values()]
    with con() as c:
        c.execute(f"UPDATE complaints SET {sets} WHERE id=?", vals + [cid])


def query(where="1=1", args=(), limit=500, order="created DESC"):
    with con() as c:
        rows = c.execute(f"SELECT * FROM complaints WHERE {where} ORDER BY {order} LIMIT ?", (*args, limit)).fetchall()
    return [row2dict(r) for r in rows]


# ------------------------------------------------------------------ geo
def haversine(a_lat, a_lng, b_lat, b_lng):
    R = 6371000
    p1, p2 = math.radians(a_lat), math.radians(b_lat)
    dp, dl = p2 - p1, math.radians(b_lng - a_lng)
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * R * math.asin(math.sqrt(h))


def nearest(lat, lng, n=6, soha=None):
    out = []
    for b in BIZ:
        d = haversine(lat, lng, b["lat"], b["lng"])
        score = d * (0.6 if soha and b["soha"] == soha else 1)
        out.append((score, round(d), b))
    out.sort(key=lambda x: x[0])
    return [dict(b, masofa=d) for _, d, b in out[:n]]


# ------------------------------------------------------------------ xavf
W = {"past": 1, "o'rta": 2, "yuqori": 3}


def risk_table(now=None):
    now = now or time.time()
    since = now - 30 * 86400
    stats = {b["id"]: {"ball": 0, "soni": 0, "soni_24": 0, "yuqori_7": 0, "javobsiz": 0} for b in BIZ}
    with con() as c:
        rows = c.execute("SELECT business_id, created, jiddiylik, status, deadline FROM complaints WHERE created>=? AND business_id IS NOT NULL",
                         (since,)).fetchall()
    for r in rows:
        s = stats.get(r["business_id"])
        if not s:
            continue
        s["soni"] += 1
        s["ball"] += W.get(r["jiddiylik"], 1)
        if r["created"] >= now - 86400:
            s["soni_24"] += 1
        if r["jiddiylik"] == "yuqori" and r["created"] >= now - 7 * 86400:
            s["yuqori_7"] += 1
        if r["status"] in ("organda", "boshqarmada") and r["deadline"] and r["deadline"] < now:
            s["javobsiz"] += 1
            s["ball"] += 2
    for bid, s in stats.items():
        s["rang"] = "qizil" if s["ball"] >= 14 or s["soni_24"] >= 5 else "sariq" if s["ball"] >= 6 else "yashil"
    return stats


def reputation_table(now=None):
    """Reyting shikoyatlar soniga emas, ularni qanchalik hal qilganiga qarab:
    hal qilish ulushi (45%), muddatida javob (25%), iste'molchi bahosi (30%)."""
    now = now or time.time()
    st = {b["id"]: {"jami": 0, "baholanadi": 0, "hal": 0, "muddatida": 0, "baholar": []} for b in BIZ}
    with con() as c:
        rows = c.execute("SELECT business_id, created, status, deadline, biz_reply_at, baho FROM complaints WHERE created>=? AND business_id IS NOT NULL",
                         (now - 90 * 86400,)).fetchall()
    for r in rows:
        s = st.get(r["business_id"])
        if not s:
            continue
        s["jami"] += 1
        if r["baho"]:
            s["baholar"].append(r["baho"])
        if r["created"] > now - 3 * 86400 and r["status"] not in ("mchj_javob", "hal_qilindi"):
            continue  # hali javob berish uchun vaqt bor — baholanmaydi
        s["baholanadi"] += 1
        if r["status"] in ("mchj_javob", "hal_qilindi"):
            s["hal"] += 1
        if r["biz_reply_at"] and r["deadline"] and r["biz_reply_at"] <= r["deadline"]:
            s["muddatida"] += 1
    out = {}
    for bid, s in st.items():
        n = s["baholanadi"]
        avg = sum(s["baholar"]) / len(s["baholar"]) if s["baholar"] else None
        if n == 0:
            score = None
        else:
            score = round(100 * (.45 * s["hal"] / n + .25 * s["muddatida"] / n + .30 * (((avg - 1) / 4) if avg else .6)))
        rang = "yashil" if score is None or score >= 75 else "sariq" if score >= 55 else "qizil"
        out[bid] = {"ball": score, "rang": rang, "jami": s["jami"], "baholanadi": n,
                    "hal_ulushi": round(s["hal"] / n, 2) if n else None, "muddatida_ulushi": round(s["muddatida"] / n, 2) if n else None,
                    "baho": round(avg, 2) if avg else None, "baho_soni": len(s["baholar"])}
    return out


def alerts():
    out = []
    rt = risk_table()
    for bid, s in rt.items():
        b = BIZ_BY_ID[bid]
        if s["soni_24"] >= 4:
            out.append({"business": b, "turi": "tez_osish", "daraja": "yuqori",
                        "matn": f"{b['nom']} — 24 soatda {s['soni_24']} ta shikoyat", "stat": s})
        elif s["yuqori_7"] >= 3:
            out.append({"business": b, "turi": "jiddiy", "daraja": "yuqori",
                        "matn": f"{b['nom']} — 7 kunda {s['yuqori_7']} ta yuqori jiddiylikdagi shikoyat", "stat": s})
        elif s["javobsiz"] >= 3:
            out.append({"business": b, "turi": "javobsiz", "daraja": "o'rta",
                        "matn": f"{b['nom']} — {s['javobsiz']} ta murojaatga muddatida javob bermagan", "stat": s})
    out.sort(key=lambda a: (a["daraja"] != "yuqori", -a["stat"]["soni_24"], -a["stat"]["ball"]))
    return out


# ------------------------------------------------------------------ demo ma'lumot
def seed(c, n=420):
    """Panel bo'sh ko'rinmasligi uchun sintetik murojaatlar (demo=1 belgisi bilan)."""
    import ai
    rnd = random.Random(7)
    rows = list(csv.DictReader(open(config.DATA / "complaints_synth.csv", encoding="utf-8")))
    rnd.shuffle(rows)
    now = time.time()
    hot = BIZ[0]["id"]  # "Baraka Savdo" — demo ogohlantirish uchun
    hot_rows = [r for r in rows if r["organ"] == "SES"][:7]
    sifat = {b["id"]: rnd.choice([rnd.uniform(.25, .55), rnd.uniform(.55, .85), rnd.uniform(.8, 1), rnd.uniform(.8, 1)]) for b in BIZ}
    pick = hot_rows + rows[:n]
    for i, r in enumerate(pick):
        if i < len(hot_rows):
            b = BIZ_BY_ID[hot]; age = rnd.uniform(0.2, 20) * 3600
        else:
            cand = [x for x in BIZ if x["soha"] == r["soha"]] or BIZ
            # ba'zi MChJlarga ko'proq shikoyat (realistik taqsimot)
            b = rnd.choice(cand[:max(2, len(cand) // 3)] if rnd.random() < .45 else cand)
            age = rnd.expovariate(1 / (9 * 86400))
            age = min(age, 29 * 86400)
        created = now - age
        res = ai.classify(r["matn"])
        q = sifat[b["id"]]
        if age > 4 * 86400:
            st = "organda" if rnd.random() > q else rnd.choices(["mchj_javob", "hal_qilindi"], [.35, .65])[0]
        elif age > 86400:
            st = rnd.choices(["organda", "mchj_javob", "hal_qilindi"], [1.2 - q, .4 * q, .3 * q])[0]
        else:
            st = rnd.choice(["boshqarmada", "organda"])
        events = ev([], "yuborildi", "Murojaat ilova orqali yuborildi", created)
        ev(events, "boshqarmada", config.HUDUDIY_BOSHQARMA, created + 60)
        fwd = None
        if STATUS.index(st) >= 2:
            # ko'pchiligi muddatida, ozgina qismi kechikkan (panelda nazorat uchun)
            fwd = created + (rnd.uniform(1, 4) if rnd.random() < .93 else rnd.uniform(5.2, 7)) * 86400 if age > 86400 else created + 3600
            fwd = min(fwd, now - 60)
            ev(events, "organda", "Yo'naltirildi: " + ", ".join(y["qisqa"] for y in res["yo_nalish"]), fwd)
            if any(o != "RAQOBAT" for o in res["organlar"]):
                ev(events, "xabar", "Murojaatchiga elektron xabar yuborildi — O'RQ-445, 25-modda", fwd + 60)
        reply = reply_at = baho = None
        if STATUS.index(st) >= 3:
            reply_at = created + (rnd.uniform(4, 60) if rnd.random() < q else rnd.uniform(80, 140)) * 3600
            if st == "hal_qilindi" and rnd.random() < .7:
                baho = max(1, min(5, round(rnd.gauss(1.5 + 3.5 * q, .8))))
            reply = rnd.choice(["Mahsulot sotuvdan olindi, xaridorga pul qaytarildi.", "Xodim bilan tushuntirish ishi olib borildi.",
                                "Tovar almashtirib berildi.", "Kassa apparati sozlandi, chek beriladi."])
            ev(events, "mchj_javob", reply, reply_at)
        if st == "hal_qilindi":
            ev(events, "hal_qilindi", "Murojaat ko'rib chiqildi va yopildi", created + 50 * 3600)
        insert(c, {"created": created, "device": "demo", "lang": "uz", "text": r["matn"], "tur": res["tur"], "organ": res["organ"],
                   "organlar": res["organlar"], "soha": r["soha"], "jiddiylik": res["jiddiylik"], "ishonch": res["ishonch"], "ai": res,
                   "business_id": b["id"], "tuman": b["tuman"], "lat": b["lat"], "lng": b["lng"], "status": st, "events": events,
                   "deadline": created + config.BIZ_JAVOB_SOAT * 3600, "biz_reply": reply, "biz_reply_at": reply_at, "baho": baho, "demo": 1,
                   "yonaltirish_muddati": created + 5 * 86400, "yonaltirildi_at": fwd, "korib_muddati": created + 15 * 86400,
                   "organ_nomi": ai.TAX["organlar"][res["organ"]], "boshqarma": boshqarma(res["organ"]),
                   "muallif": sintetik_muallif(rnd, b), "mazmun": r["matn"], "tashkilotga_at": created + 60})


ISM = ["Aliyev Jasur", "Karimova Dilnoza", "Rahimov Bekzod", "Yusupova Madina", "Tursunov Sardor", "Nazarova Gulnora", "Ergashev Otabek",
       "Saidova Nilufar", "Qodirov Javohir", "Mirzayeva Shahnoza", "Hasanov Ulug'bek", "Abdullayeva Kamola"]
BAND = ["Ishlaydi", "Ishlaydi", "Ishlaydi", "Talaba", "Nafaqada", "Ishlamaydi", "Tadbirkor"]


def sintetik_muallif(rnd, b):
    """Demo murojaatlar uchun to'qima muallif (haqiqiy shaxs emas)."""
    ism = rnd.choice(ISM)
    ayol = ism.split()[0].endswith("a")
    return {"fio": ism + (" qizi" if ayol else " o'g'li") + " (namuna)", "manzil": f"Toshkent shahri, {b.get('tuman', '')} tumani (namuna)",
            "jinsi": "Ayol" if ayol else "Erkak", "tugilgan": str(rnd.randint(1960, 2006)), "bandlik": rnd.choice(BAND),
            "telefon": "+998 9X XXX-XX-XX (namuna)", "qoshimcha_telefon": "—", "oneid": True, "manba": "sintetik"}


BOSHQARMA = {"RAQOBAT": "Toshkent shahar hududiy boshqarmasi", "SES": "Toshkent shahar sanitariya-epidemiologik osoyishtalik va jamoat salomatligi boshqarmasi",
             "SOLIQ": "Toshkent shahar soliq boshqarmasi", "OZSTANDART": "Toshkent shahar hududiy bo'linmasi"}


def boshqarma(organ):
    return BOSHQARMA.get(organ, "Toshkent shahar hududiy boshqarmasi")


# ------------------------------------------------------------------ foydalanuvchilar (OneID) va tariflar
PLANS = {
    "standart": {"nom": "Standart", "narx": 0, "kredit": 30, "imkoniyat": ["Ovozli maslahat (bobo)", "Murojaat yuborish — har doim bepul", "Holat kuzatish va dalillar arxivi"]},
    "pro": {"nom": "Pro", "narx": 29000, "kredit": 300, "imkoniyat": ["Standart + ", "Arizaga huquqiy baho (Fuqarolik kodeksi va iste'molchi qonunlari)", "Sotuvchi bilan kelishuv xatlari", "Ustuvor ovozli javob"]},
    "premium": {"nom": "Premium", "narx": 79000, "kredit": 1000, "imkoniyat": ["Pro + ", "AI advokat: chuqur huquqiy tahlil va sudga da'vo arizasi loyihasi", "Murakkab ishlar bo'yicha bosqichma-bosqich reja", "Oilaviy (3 foydalanuvchi)"]},
}
NARX = {"chat": 1, "huquqiy_baho": 5, "advokat": 10}
QOSHIMCHA_PAKET = {"kredit": 100, "narx": 10000}


def davr():
    return datetime.now().strftime("%Y-%m")


def user_get(uid):
    if not uid:
        return None
    with con() as c:
        r = c.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()
    if not r:
        return None
    u = dict(r)
    if u.get("davr") != davr():
        u["kredit_sarf"] = 0; u["davr"] = davr()
        with con() as c:
            c.execute("UPDATE users SET kredit_sarf=0, davr=? WHERE id=?", (u["davr"], uid))
    p = PLANS[u["plan"]]
    u["kredit_limit"] = p["kredit"]; u["kredit_qoldi"] = max(0, p["kredit"] - u["kredit_sarf"])
    return u


def user_upsert(d):
    with con() as c:
        c.execute("""INSERT INTO users(id,fio,tugilgan,manzil,jshshir,manba,plan,kredit_sarf,davr,created,jinsi,bandlik,telefon)
                     VALUES(?,?,?,?,?,?,COALESCE(?, 'standart'),0,?,?,?,?,?)
                     ON CONFLICT(id) DO UPDATE SET fio=excluded.fio, tugilgan=excluded.tugilgan, manzil=excluded.manzil, jshshir=excluded.jshshir,
                       jinsi=excluded.jinsi, bandlik=excluded.bandlik, telefon=excluded.telefon""",
                  (d["id"], d["fio"], d["tugilgan"], d["manzil"], d.get("jshshir"), d.get("manba", "oneid"), d.get("plan"), davr(), time.time(),
                   d.get("jinsi"), d.get("bandlik"), d.get("telefon")))
    return user_get(d["id"])


def spend(uid, amal):
    """Kredit yechish. Yetmasa False."""
    u = user_get(uid)
    narx = NARX.get(amal, 1)
    if not u:
        return True  # tizimga kirmagan — chat (1 kredit) cheklanmaydi, pullik imkoniyatlar UIda yopiq
    if u["kredit_qoldi"] < narx:
        return False
    with con() as c:
        c.execute("UPDATE users SET kredit_sarf=kredit_sarf+? WHERE id=?", (narx, uid))
    return True


def fmt_time(ts):
    return datetime.fromtimestamp(ts).strftime("%d.%m.%Y %H:%M")
