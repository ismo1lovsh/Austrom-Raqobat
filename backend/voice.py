"""VoiceLab orqali ovoz: nutq -> matn (STT), matn -> nutq (TTS). Docs: https://docs.voicelab.uz"""
import time
import uuid

import httpx

import config

VL = config.VOICELAB_BASE + "/v1"
_vid = {}


def enabled():
    return bool(config.VOICELAB_API_KEY)


def _h(extra=None):
    return {"Authorization": f"Bearer {config.VOICELAB_API_KEY}", **(extra or {})}


def _voice(lang):
    if lang == "uz" and config.VOICELAB_VOICE_ID:
        return config.VOICELAB_VOICE_ID
    if lang not in _vid:
        r = httpx.get(f"{VL}/voices", headers=_h(), params={"language": lang}, timeout=30)
        r.raise_for_status()
        d = r.json()
        items = d if isinstance(d, list) else next((d[k] for k in ("voices", "data", "items") if isinstance(d.get(k), list)), [])
        _vid[lang] = (items[0].get("voice_id") or items[0].get("id")) if items else None
    return _vid[lang]


def stt(audio: bytes, filename: str, ctype: str, lang: str = "uz") -> str:
    lg = "ru" if lang == "ru" else "uz"
    r = httpx.post(f"{VL}/stt", headers=_h({"Idempotency-Key": str(uuid.uuid4())}), data={"language": lg, "include_speakers": "false"},
                   files={"audio": (filename or "ovoz.wav", audio, ctype or "audio/wav")}, timeout=90)
    if r.status_code in (400, 422):
        r = httpx.post(f"{VL}/stt", headers=_h({"Idempotency-Key": str(uuid.uuid4())}), data={"language": "auto", "include_speakers": "false"},
                       files={"audio": (filename or "ovoz.wav", audio, ctype or "audio/wav")}, timeout=90)
    if r.status_code >= 400:
        raise RuntimeError(f"VoiceLab STT {r.status_code}: {r.text[:200]}")
    job = r.json()
    if job.get("transcript") and job.get("status") in (None, "completed"):
        return job["transcript"].strip()
    t0 = time.time()
    while time.time() - t0 < 45:
        g = httpx.get(f"{VL}/stt/transcriptions/{job['id']}", headers=_h(), timeout=30)
        g.raise_for_status()
        d = g.json()
        if d.get("status") == "completed":
            return (d.get("transcript") or "").strip()
        if d.get("status") == "failed":
            print("VoiceLab STT javobi:", d)
            raise RuntimeError("VoiceLab transkripsiyani bajara olmadi: " + str(d.get("error") or d.get("message") or d.get("detail") or d)[:200])
        time.sleep(float(g.headers.get("Retry-After", 1)))
    raise RuntimeError("STT vaqti tugadi")


def tts(text: str, lang: str = "uz") -> bytes:
    lg = "ru" if lang == "ru" else "uz"
    body = {"text": text[:3000], "language": lg, "speed": 1}
    v = _voice(lg)
    if v:
        body["voice_id"] = v
    if config.VOICELAB_MODEL and lg == "uz":
        body["model_id"] = config.VOICELAB_MODEL
    r = httpx.post(f"{VL}/tts", headers=_h({"Idempotency-Key": "tts-" + uuid.uuid4().hex}), json=body, timeout=120)
    if r.status_code == 200:
        return r.content
    if r.status_code != 202:
        raise RuntimeError(f"TTS {r.status_code}: {r.text[:200]}")
    job = r.json()
    url = job.get("status_url") or f"{VL}/tts/{job['id']}"
    if url.startswith("/"):
        url = config.VOICELAB_BASE + url
    t0 = time.time()
    while time.time() - t0 < 60:
        g = httpx.get(url, headers=_h(), timeout=60, follow_redirects=True)
        g.raise_for_status()
        if g.headers.get("content-type", "").startswith("audio/"):
            return g.content
        d = g.json()
        link = d.get("audio_url") or d.get("url") or (d.get("result") or {}).get("audio_url")
        if d.get("status") == "completed" and link:
            return httpx.get(link, timeout=60, follow_redirects=True).content
        if d.get("status") == "failed":
            raise RuntimeError("TTS xatosi")
        time.sleep(float(g.headers.get("Retry-After", 1)))
    raise RuntimeError("TTS vaqti tugadi")
