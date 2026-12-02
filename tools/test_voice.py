"""VoiceLab ulanishini tekshirish:  python tools/test_voice.py  [ixtiyoriy: ovoz.wav]
1) TTS: matndan ovoz yaratadi -> tools/test_tts.wav
2) STT: o'sha (yoki berilgan) faylni matnga aylantiradi
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))
import httpx  # noqa: E402
import config  # noqa: E402
import voice  # noqa: E402

print("Kalit bormi:", bool(config.VOICELAB_API_KEY), "| BASE:", config.VOICELAB_BASE)
r = httpx.get(f"{voice.VL}/voices", headers=voice._h(), params={"language": "uz"}, timeout=30)
print("voices:", r.status_code, r.text[:300])
out = Path(__file__).with_name("test_tts.wav")
try:
    out.write_bytes(voice.tts("Assalomu alaykum. Do'kondan muddati o'tgan sut sotib oldim.", "uz"))
    print("TTS OK ->", out, out.stat().st_size, "bayt")
except Exception as e:
    print("TTS XATO:", e)
src = Path(sys.argv[1]) if len(sys.argv) > 1 else out
if src.exists():
    try:
        print("STT natija:", voice.stt(src.read_bytes(), src.name, "audio/wav", "uz"))
    except Exception as e:
        print("STT XATO:", e)

# Claude kalitini tekshirish
import llm  # noqa: E402
if llm.enabled():
    try:
        m = llm.client().messages.create(model=config.CLAUDE_MODEL, max_tokens=20, messages=[{"role": "user", "content": "Salom"}])
        print("Claude OK:", m.content[0].text[:60])
    except Exception as e:
        print("Claude XATO:", str(e)[:300])
else:
    print("Claude kaliti yo'q")
