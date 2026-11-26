#!/usr/bin/env python3
"""BoloPadhai server — Python stdlib only (http.server).

Routes:
  GET  /                  -> public/index.html
  GET  /api/health        -> provider + model status (no key ever leaked)
  POST /api/ask           {"question": "..."} -> brain answer (+ mock TTS note)
  POST /api/voice         multipart audio -> mock/real STT, then brain answer
  GET  /api/history       -> last 20 turns
  GET  /api/config        -> provider/model names only

Run:  python3 server.py            (http://localhost:8000)
      GNANI_PROVIDER=real GNANI_API_KEY=... python3 server.py
"""
import cgi
import json
import os
import shutil
import subprocess
import tempfile
import time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

from bolopadhai import config
from bolopadhai.brain import answer_doubt
from bolopadhai.gnani_client import GnaniError, get_provider
from bolopadhai.store import append, recent

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PUBLIC_DIR = os.path.join(BASE_DIR, "public")
DATA_DIR = os.path.join(BASE_DIR, "data")
PORT = int(os.environ.get("PORT", "8000"))
# Render / any host needs 0.0.0.0; localhost dev still reaches it fine.
HOST = os.environ.get("HOST", "0.0.0.0")


def _transcode_webm_to_wav(audio_bytes):
    """Gnani STT accepts .wav/.mp3/.flac/.ogg/.m4a/.aac — NOT .webm
    (official SDK list). Browsers record webm by default, so when ffmpeg
    is available (local dev), transcode to 16kHz mono wav first. Returns
    (bytes, filename) or (None, None) when ffmpeg is absent — the caller
    then sends the webm as-is and reports the API's answer honestly."""
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        return None, None
    with tempfile.TemporaryDirectory() as d:
        src, dst = os.path.join(d, "in.webm"), os.path.join(d, "out.wav")
        with open(src, "wb") as f:
            f.write(audio_bytes)
        r = subprocess.run([ffmpeg, "-y", "-v", "error", "-i", src,
                            "-ar", "16000", "-ac", "1", dst],
                           capture_output=True, timeout=30)
        if r.returncode != 0:
            return None, None
        with open(dst, "rb") as f:
            return f.read(), "recording.wav"
    return None, None


def _send(handler, status, payload, ctype="application/json"):
    body = json.dumps(payload, ensure_ascii=False).encode()
    handler.send_response(status)
    handler.send_header("Content-Type", ctype + "; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.end_headers()
    handler.wfile.write(body)


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=PUBLIC_DIR, **kw)

    def log_message(self, *a):  # keep test output clean
        pass

    # -- helpers ------------------------------------------------------
    def _json_body(self):
        n = int(self.headers.get("Content-Length") or 0)
        if n <= 0 or n > 1_000_000:
            return {}
        try:
            return json.loads(self.rfile.read(n).decode("utf-8"))
        except ValueError:
            return {}

    def _provider_status(self):
        try:
            p = get_provider()
            return {"provider": p.name, "ok": True}
        except Exception as e:  # noqa: BLE001 — surface config errors honestly
            return {"provider": config.PROVIDER, "ok": False, "error": str(e)}

    # -- GET ----------------------------------------------------------
    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/api/health":
            st = self._provider_status()
            return _send(self, 200, {
                "app": config.APP_NAME, "status": "ok",
                "provider": st, "stt_model": config.STT_MODEL,
                "tts_model": config.TTS_MODEL,
                "stt_format": config.STT_FORMAT,
                "evon": "not-wired — no public Evon endpoint exists "
                        "(confirmed on console + docs + SDK, see API_WIRING.md)",
            })
        if path == "/api/config":
            return _send(self, 200, {
                "provider": config.PROVIDER, "stt_model": config.STT_MODEL,
                "tts_model": config.TTS_MODEL, "stt_lang": config.DEFAULT_STT_LANG,
                "tts_lang": config.DEFAULT_TTS_LANG, "has_key": bool(config.API_KEY),
            })
        if path == "/api/history":
            return _send(self, 200, {"history": recent(DATA_DIR)})
        if path in ("/", "/index.html"):
            return super().do_GET()
        return super().do_GET()

    # -- POST ---------------------------------------------------------
    def do_POST(self):
        path = urlparse(self.path).path
        if path == "/api/ask":
            body = self._json_body()
            result = answer_doubt(body.get("question", ""), config.PROVIDER)
            if not result.get("ok"):
                return _send(self, 400, result)
            # TTS note: mock = browser voice stand-in; real = Timbre audio.
            try:
                tts = get_provider().synthesize(result["answer"])
            except Exception as e:  # noqa: BLE001
                tts = {"provider": config.PROVIDER, "audio_available": False,
                       "mock_note": str(e)}
            result["tts"] = tts
            append(DATA_DIR, {"ts": time.time(), "type": "text",
                              "question": result["question"],
                              "mix": result["mix"], "source": result["source"]})
            return _send(self, 200, result)

        if path == "/api/voice":
            form = cgi.FieldStorage(fp=self.rfile, headers=self.headers,
                                    environ={"REQUEST_METHOD": "POST",
                                             "CONTENT_TYPE": self.headers.get("Content-Type")})
            item = form["audio"] if "audio" in form else None
            audio = item.file.read() if item is not None and item.file else b""
            if len(audio) > 10_000_000:
                return _send(self, 413, {"ok": False, "error": "Audio > 10 MB."})
            filename = getattr(item, "filename", "recording.webm") or "recording.webm"
            transcoded = False
            if filename.lower().endswith(".webm"):
                wav, wav_name = _transcode_webm_to_wav(audio)
                if wav:
                    audio, filename, transcoded = wav, wav_name, True
            try:
                stt = get_provider().transcribe(audio, filename)
            except (GnaniError, NotImplementedError) as e:
                return _send(self, 502, {"ok": False, "error": str(e)})
            if transcoded:
                stt["transcoded"] = "webm -> wav (ffmpeg)"
            text = (stt.get("text") or "").strip()
            if not text:
                # Mock STT cannot hear audio — say so, don't invent a transcript.
                return _send(self, 200, {"ok": False, "stt": stt,
                                         "error": stt.get("mock_note")
                                         or "No transcript returned."})
            result = answer_doubt(text, config.PROVIDER)
            result["stt"] = stt
            if result.get("ok"):
                try:
                    result["tts"] = get_provider().synthesize(result["answer"])
                except Exception as e:  # noqa: BLE001
                    result["tts"] = {"audio_available": False, "mock_note": str(e)}
                append(DATA_DIR, {"ts": time.time(), "type": "voice",
                                  "question": text, "mix": result["mix"],
                                  "source": result["source"]})
            return _send(self, 200, result)

        return _send(self, 404, {"ok": False, "error": "Unknown route: " + path})


def main():
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"BoloPadhai on http://{HOST}:{PORT}  provider={config.PROVIDER} "
          f"stt={config.STT_MODEL} tts={config.TTS_MODEL}")
    server.serve_forever()


if __name__ == "__main__":
    main()
