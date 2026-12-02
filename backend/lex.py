"""lex.uz havolasidan qonun matnini avtomatik yuklash.

  python tools/lex_yukla.py https://lex.uz/uz/docs/-3336169
yoki panel -> «Qonunlar bazasi» -> lex.uz havolasi.

Natija: data/qonunlar/<nom>.txt  (1-qator — qonun nomi, 2-qator — manba havolasi, keyin «N-modda. Sarlavha» + matn)
"""
import re
from pathlib import Path

import httpx
from bs4 import BeautifulSoup

import config

MODDA = re.compile(r"^\s*(\d+(?:[¹²³⁴⁵⁶⁷⁸⁹⁰]+|-\d+)?)\s*-\s*(?:modda|модда)\.?\s*(.*)$", re.I)
QOSHIMCHA = re.compile(r"^\(.*(tahrir|qo.?shilgan|chiqarilgan|редакц|киритилган|o.?zgartir).*\)$", re.I)
DATE = re.compile(r"(\d{2})\.(\d{2})\.(\d{4})")
JUNK = re.compile(r"(Hujjatga taklif yuborish|Audioni tinglash|Hujjat elementidan havola olish|Ҳужжатга таклиф юбориш|Аудиони тинглаш|Ҳужжат элементидан ҳавола олиш|Oldingi tahrirga qarang\.?|Олдинги таҳрирга қаранг\.?)")


def variants(url):
    m = re.search(r"(-?\d{5,})", url)
    if not m or "lex.uz" not in url:
        return [url]
    n = m.group(1).lstrip("-")
    out = [url]
    for i in (f"-{n}", n):
        for v in (f"https://lex.uz/uz/docs/{i}", f"https://lex.uz/docs/{i}", f"https://lex.uz/uz/acts/{i}", f"https://lex.uz/acts/{i}"):
            if v not in out:
                out.append(v)
    return out


def _title(soup):
    head = soup.find("div", class_="ACT_TITLE")
    if head and len(head.get_text(strip=True)) > 8:
        t = head.get_text(" ", strip=True)
        return t[0] + t[1:].lower() if t.isupper() else t
    raw = (soup.title.get_text(" ", strip=True) if soup.title else "").replace("\xa0", " ")
    m = DATE.search(raw)
    return (raw[m.end():] if m else raw).strip(" .") or "Nomsiz hujjat"


def parse(html):
    soup = BeautifulSoup(html, "html.parser")
    title = _title(soup)
    arts, cur = [], None
    blocks = soup.find_all("div", class_=["CLAUSE_DEFAULT", "ACT_TEXT", "CHANGES_ORIGINS"])
    for b in blocks:
        cls = b.get("class", [])
        txt = re.sub(r"\s+", " ", JUNK.sub("", b.get_text(" ", strip=True).replace("\xa0", " "))).strip()
        if not txt or "CHANGES_ORIGINS" in cls:
            continue
        m = MODDA.match(txt) if "CLAUSE_DEFAULT" in cls else None
        if m:
            if cur:
                arts.append(cur)
            cur = {"n": m.group(1), "t": m.group(2).strip(" ."), "x": []}
        elif cur is not None and "ACT_TEXT" in cls and not QOSHIMCHA.match(txt):
            cur["x"].append(txt)
    if cur:
        arts.append(cur)
    if len(arts) < 3:  # zaxira: oddiy matn bo'yicha
        for t in soup(["script", "style", "nav", "header", "footer", "noscript"]):
            t.decompose()
        arts, cur = [], None
        for line in (JUNK.sub("", l).strip() for l in soup.get_text("\n").split("\n")):
            if not line:
                continue
            m = MODDA.match(line) if len(line) < 260 else None
            if m:
                if cur:
                    arts.append(cur)
                cur = {"n": m.group(1), "t": m.group(2).strip(" ."), "x": []}
            elif cur is not None and not QOSHIMCHA.match(line):
                cur["x"].append(line)
        if cur:
            arts.append(cur)
    best = {}  # mundarija + asosiy matn takrorlansa — uzunini qoldiramiz
    for a in arts:
        if a["x"] and (a["n"] not in best or len(" ".join(a["x"])) > len(" ".join(best[a["n"]]["x"]))):
            best[a["n"]] = a
    order = []
    for a in arts:
        if a["n"] in best and best[a["n"]] not in order:
            order.append(best[a["n"]])
    return title, order


def slug(title):
    s = re.sub(r"[^a-z0-9]+", "_", title.lower().replace("ʻ", "").replace("'", "").replace("‘", ""))[:60].strip("_")
    return s or "qonun"


def fetch_save(url: str) -> dict:
    last = ""
    for u in variants(url.strip()):
        try:
            r = httpx.get(u, timeout=60, follow_redirects=True, headers={"User-Agent": "Mozilla/5.0 (Donishmand AI)"})
            r.raise_for_status()
            title, arts = parse(r.text)
            if len(arts) >= 2:
                break
            last = f"{u}: moddalar topilmadi"
        except Exception as e:
            last = f"{u}: {e}"
    else:
        raise RuntimeError(f"lex.uz dan o'qib bo'lmadi ({last})")
    lines = [title, f"Manba: {url.strip()}", ""]
    for a in arts:
        lines.append(f"{a['n']}-modda. {a['t']}")
        lines += a["x"]
        lines.append("")
    p = config.DATA / "qonunlar" / f"{slug(title)}.txt"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("\n".join(lines), encoding="utf-8")
    return {"qonun": title, "moddalar": len(arts), "fayl": p.name, "url": url}


# ------------------------------------------------------------------ katalog: ishga tushganda yetishmaganlarini avtomatik yuklash
import json
import threading

HOLAT = {"jarayon": False, "xabar": [], "katalog": []}


def _katalog():
    p = config.DATA / "qonunlar" / "katalog.json"
    return json.load(open(p, encoding="utf-8")) if p.exists() else []


def _bor_urllar():
    out = set()
    for p in (config.DATA / "qonunlar").glob("*.txt"):
        for line in p.read_text(encoding="utf-8", errors="ignore").splitlines()[:3]:
            if line.lower().startswith("manba:"):
                out.add(re.sub(r"\D", "", line.split(":", 1)[1]))
    return out


def sync_katalog(on_done=None):
    """katalog.json dagi qonunlardan yuklanmaganlarini lex.uz dan oladi (fon rejimida)."""
    def run():
        HOLAT["jarayon"] = True
        bor = _bor_urllar()
        for k in _katalog():
            if re.sub(r"\D", "", k["url"]) in bor:
                continue
            try:
                r = fetch_save(k["url"])
                HOLAT["xabar"].append(f"OK: {r['qonun']} — {r['moddalar']} modda")
            except Exception as e:
                HOLAT["xabar"].append(f"XATO: {k['nom']} — {str(e)[:120]}")
        HOLAT["jarayon"] = False
        if on_done:
            on_done()
    threading.Thread(target=run, daemon=True).start()
