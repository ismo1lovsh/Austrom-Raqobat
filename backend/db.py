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
        for col in ("yonaltirish_muddati", "yonaltirildi_at"):
            if col not in cols:
                c.execute(f"ALTER TABLE complaints ADD COLUMN {col} REAL")
        if c.execute("SELECT COUNT(*) FROM complaints").fetchone()[0] == 0:
            seed(c)


def row2dict(r):
    d = dict(r)
    for k in ("organlar", "ai", "ocr", "files", "events", "decision"):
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
        c.execute("UPDATE complaints SET code=? WHERE id=?", (f"2026-{4000 + cid:05d}", cid))
    return cid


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
        if age > 4 * 86400:
            st = rnd.choices(["organda", "mchj_javob", "hal_qilindi"], [.05, .3, .65])[0]
        elif age > 86400:
            st = rnd.choices(["organda", "mchj_javob", "hal_qilindi"], [.45, .35, .2])[0]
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
        reply = None
        if STATUS.index(st) >= 3:
            reply = rnd.choice(["Mahsulot sotuvdan olindi, xaridorga pul qaytarildi.", "Xodim bilan tushuntirish ishi olib borildi.",
                                "Tovar almashtirib berildi.", "Kassa apparati sozlandi, chek beriladi."])
            ev(events, "mchj_javob", reply, created + 30 * 3600)
        if st == "hal_qilindi":
            ev(events, "hal_qilindi", "Murojaat ko'rib chiqildi va yopildi", created + 50 * 3600)
        insert(c, {"created": created, "device": "demo", "lang": "uz", "text": r["matn"], "tur": res["tur"], "organ": res["organ"],
                   "organlar": res["organlar"], "soha": r["soha"], "jiddiylik": res["jiddiylik"], "ishonch": res["ishonch"], "ai": res,
                   "business_id": b["id"], "tuman": b["tuman"], "lat": b["lat"], "lng": b["lng"], "status": st, "events": events,
                   "deadline": created + config.BIZ_JAVOB_SOAT * 3600, "biz_reply": reply, "demo": 1,
                   "yonaltirish_muddati": created + 5 * 86400, "yonaltirildi_at": fwd})


def fmt_time(ts):
    return datetime.fromtimestamp(ts).strftime("%d.%m.%Y %H:%M")
