"""Gnani client — one interface, two providers.

MOCK (default): clearly labelled, no network, no key. Lets the whole
voice loop (record -> transcript -> answer -> spoken reply) run today.
REAL: stdlib urllib calls to https://api.vachana.ai with the
`X-API-Key-ID` header. Request shapes verified 12 Nov 2026 against the
official `gnani-vachana` 0.9.0 SDK source (PyPI) — NOT guessed:
  STT  POST https://api.vachana.ai/stt/v3
       multipart, file field `audio_file`, form fields `language_code`,
       `format`, `model`. Response JSON: `success`, `request_id`,
       `transcript`; prisma-v3.0 adds `detected_language_code`,
       `truncated`. Supported audio extensions: .wav .mp3 .flac .ogg
       .m4a .aac — NOTE: .webm is NOT in the SDK's list, so the browser
       prefers MediaRecorder `audio/mp4` (see public/app.js) and the
       server transcodes webm -> wav with ffmpeg when available.
  TTS  POST https://api.vachana.ai/api/v1/tts/inference
       JSON {text, model, voice (REQUIRED for timbre models), language,
       speed, audio_config {sample_rate, encoding, num_channels,
       sample_width, container}}. language must be one of auto, hi-IN,
       en-IN, ta-IN, te-IN, kn-IN, ml-IN, mr-IN, bn-IN, gu-IN, pa-IN
       (bare "hi" is NOT accepted). Returns audio bytes (wav container
       by default); an error is JSON with `error`/`detail`.
  TTS stream POST https://api.v1/tts/sse (not used here)
  STT stream wss://api.vachana.ai/stt/v3/stream (not implemented here;
       stdlib has no WebSocket client — add `websockets` later if needed)

Evon v3.3 (reasoning): NO public REST endpoint exists — confirmed
12 Nov 2026 on the Gnani console, docs.gnani.ai and the SDK.
RealGnaniProvider.reason() therefore raises NotImplementedError with
that fact, rather than inventing an endpoint. Until an Evon endpoint
is published, the app uses its local grounded knowledge bank
(brain.py) for reasoning and labels it as such in the UI. Do NOT
guess an Evon URL.
"""
import json
import urllib.error
import urllib.request

from . import config


class GnaniError(Exception):
    pass


# Audio extensions the Gnani STT API accepts (official SDK list).
STT_SUPPORTED_EXTENSIONS = (".wav", ".mp3", ".flac", ".ogg", ".m4a", ".aac")


class MockProvider:
    """Clearly-labelled stand-in. Every result carries provider='mock'."""

    name = "mock"

    def transcribe(self, audio_bytes, filename="recording.webm", language=None):
        if not audio_bytes:
            raise GnaniError("mock: empty audio upload")
        return {
            "provider": "mock",
            "model": config.STT_MODEL,
            "language": language or config.DEFAULT_STT_LANG,
            # Honest mock: we cannot hear the audio without Prisma.
            # The UI tells the user to type / re-speak, or use the
            # built-in sample doubts. Never pretend this heard them.
            "text": "",
            "mock_note": (
                "MOCK STT — no real Gnani key yet, so this audio was NOT "
                "transcribed. Received %d bytes (%s). Type your doubt in "
                "the text box, or tap a sample doubt below, and the full "
                "answer + spoken-reply loop will run." % (len(audio_bytes), filename)
            ),
            "is_mock": True,
        }

    def synthesize(self, text, language=None, voice=None):
        return {
            "provider": "mock",
            "model": config.TTS_MODEL,
            "language": language or config.DEFAULT_TTS_LANG,
            "text": text,
            "audio_b64": None,
            "audio_available": False,
            "mock_note": (
                "MOCK TTS — no audio generated without a real Timbre key. "
                "The browser's built-in voice reads the answer aloud as a "
                "stand-in (labelled in the UI). Swap to real Timbre by "
                "config only — see API_WIRING.md."
            ),
            "is_mock": True,
        }

    def reason(self, prompt, language=None):
        raise NotImplementedError(
            "mock: reasoning is served by the local knowledge bank "
            "(brain.py), not by a model call. See README."
        )


class RealGnaniProvider:
    """Real Gnani REST calls. Requires GNANI_API_KEY in the environment."""

    name = "real"

    def __init__(self, api_key=None, base_url=None):
        self.api_key = (api_key or config.API_KEY).strip()
        if not self.api_key:
            raise GnaniError(
                "real provider needs GNANI_API_KEY — see API_WIRING.md. "
                "No key is stored in this repo."
            )
        self.base_url = (base_url or config.BASE_URL).rstrip("/")

    def _headers(self, content_type=None):
        h = {"X-API-Key-ID": self.api_key}
        if content_type:
            h["Content-Type"] = content_type
        return h

    def _post(self, path, data, content_type):
        req = urllib.request.Request(
            self.base_url + path, data=data,
            headers=self._headers(content_type), method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                return resp.status, resp.read()
        except urllib.error.HTTPError as e:
            raise GnaniError("Gnani %s -> HTTP %s: %s" % (path, e.code, e.read()[:500]))
        except urllib.error.URLError as e:
            raise GnaniError("Gnani %s unreachable: %s" % (path, e.reason))

    def transcribe(self, audio_bytes, filename="recording.wav", language=None,
                   fmt=None, keywords=None):
        """POST /stt/v3 — multipart audio.

        Form fields (official SDK): file field `audio_file`; `language_code`
        (e.g. "indic-auto" with prisma-v3.0), `format` ("transliterate"
        keeps Hinglish in Roman letters), `model`. Optional prisma-v3.0
        context: `keywords` (JSON array, up to 200 terms).
        Returns the parsed JSON plus the transcript text.
        """
        if not audio_bytes:
            raise GnaniError("real: empty audio upload")
        boundary = "----bolopadhai-boundary"
        lang = language or config.DEFAULT_STT_LANG
        fmt = fmt or config.STT_FORMAT
        ctype = {".wav": "audio/wav", ".mp3": "audio/mpeg",
                 ".flac": "audio/flac", ".ogg": "audio/ogg",
                 ".m4a": "audio/mp4", ".aac": "audio/aac",
                 ".webm": "audio/webm"}.get(
            "." + filename.rsplit(".", 1)[-1].lower(), "application/octet-stream")
        fields = [("language_code", lang), ("format", fmt),
                  ("model", config.STT_MODEL)]
        if keywords:
            fields.append(("keywords", json.dumps(list(keywords),
                                                  ensure_ascii=False)))
        parts = [b"--" + boundary.encode() + b"\r\n"
                 b'Content-Disposition: form-data; name="audio_file"; filename="'
                 + filename.encode() + b'"\r\n'
                 b"Content-Type: " + ctype.encode() + b"\r\n\r\n"
                 + audio_bytes + b"\r\n"]
        for name, value in fields:
            parts.append(b"--" + boundary.encode() + b"\r\n"
                         b'Content-Disposition: form-data; name="' + name.encode()
                         + b'"\r\n\r\n' + value.encode() + b"\r\n")
        body = b"".join(parts) + b"--" + boundary.encode() + b"--\r\n"
        status, raw = self._post("/stt/v3", body,
                                 "multipart/form-data; boundary=" + boundary)
        try:
            payload = json.loads(raw.decode("utf-8", "replace"))
        except ValueError:
            payload = {"raw": raw.decode("utf-8", "replace")}
        # Official response carries `transcript` (+ `success`,
        # `detected_language_code` for prisma-v3.0); keep fallbacks.
        text = (payload.get("transcript") or payload.get("text")
                or payload.get("transcription") or "")
        return {"provider": "real", "model": config.STT_MODEL,
                "language": lang, "format": fmt,
                "text": text, "status": status, "payload": payload,
                "detected_language": payload.get("detected_language_code"),
                "success": payload.get("success"), "is_mock": False}

    def synthesize(self, text, language=None, voice=None):
        """POST /api/v1/tts/inference — Timbre. Returns audio bytes (base64).

        Body (official SDK): {text, model, voice (REQUIRED), language,
        speed, audio_config {sample_rate, encoding, num_channels,
        sample_width, container}}. language "auto" lets Timbre handle
        Hinglish code-mix; container "wav" so the browser can play it
        directly as audio/wav.
        """
        import base64
        payload = {
            "text": text,
            "model": config.TTS_MODEL,
            "voice": voice or config.TTS_VOICE,
            "language": language or config.DEFAULT_TTS_LANG,
            "speed": 1.0,
            "audio_config": {"sample_rate": 48000, "encoding": "linear_pcm",
                             "num_channels": 1, "sample_width": 2,
                             "container": "wav"},
        }
        status, raw = self._post("/api/v1/tts/inference",
                                 json.dumps(payload).encode(),
                                 "application/json")
        # Success is audio bytes; an error is JSON. Tell them apart.
        try:
            err = json.loads(raw.decode("utf-8", "replace"))
            if isinstance(err, dict) and ("error" in err or "detail" in err):
                raise GnaniError("Timbre error: %s" % err)
        except ValueError:
            pass
        return {"provider": "real", "model": config.TTS_MODEL,
                "voice": payload["voice"],
                "language": payload["language"],
                "text": text, "audio_b64": base64.b64encode(raw).decode(),
                "audio_available": True, "status": status, "is_mock": False}

    def reason(self, prompt, language=None):
        raise NotImplementedError(
            "Evon v3.3: no public REST endpoint exists — confirmed 12 Nov "
            "2026 on the Gnani console, docs.gnani.ai and the official "
            "gnani-vachana SDK. Do not invent one — when Gnani publishes "
            "an Evon endpoint, implement it here. Until then the local "
            "knowledge bank (brain.py) answers, labelled as such."
        )


def get_provider():
    """Factory: 'real' only when GNANI_PROVIDER=real AND a key is set."""
    if config.PROVIDER == "real":
        return RealGnaniProvider()
    return MockProvider()
