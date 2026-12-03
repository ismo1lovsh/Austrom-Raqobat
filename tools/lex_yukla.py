"""lex.uz havolalaridan qonunlarni yuklash:
   python tools/lex_yukla.py https://lex.uz/uz/docs/-3336169 [boshqa havolalar...]
Fayllar data/qonunlar/ ga yoziladi — keyin git commit qiling (Render'da doimiy saqlanishi uchun).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))
import lex  # noqa: E402

for url in sys.argv[1:]:
    try:
        r = lex.fetch_save(url)
        print(f"OK  {r['moddalar']:4d} modda  {r['qonun']}  -> data/qonunlar/{r['fayl']}")
    except Exception as e:
        print("XATO", url, e)
