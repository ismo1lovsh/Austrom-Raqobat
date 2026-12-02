"""lex.uz dan qonunlarni yuklash (eski Donishmand kabi).

Katalogdagi hammasi (data/catalog.json), bazada yo'qlarini:
  python tools/scrape_lex.py --hammasi
Hammasini qaytadan:
  python tools/scrape_lex.py --hammasi --qayta
Bitta hujjat:
  python tools/scrape_lex.py https://lex.uz/uz/docs/-4704 IHHQ
Natija: data/articles.jsonl va data/docs.json — keyin git commit qiling.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))
import knowledge  # noqa: E402
import lex  # noqa: E402

args = sys.argv[1:]
if "--hammasi" in args:
    bor = set() if "--qayta" in args else {d["short"] for d in knowledge.docs()}
    for k in knowledge.catalog():
        if k["short"] in bor:
            print(f"bor   {k['short']:9s} {k['nom']}"); continue
        try:
            r = lex.fetch_save(k["url"], k["short"], k.get("type", ""), k.get("soha", ""))
            print(f"OK    {k['short']:9s} {r['moddalar']:4d} modda  {r['qonun']}")
        except Exception as e:
            print(f"XATO  {k['short']:9s} {e}")
elif args:
    r = lex.fetch_save(args[0], args[1] if len(args) > 1 else "")
    print(f"OK  {r['short']}  {r['moddalar']} modda  {r['qonun']}")
else:
    print(__doc__)
