"""Live-shape tests: prove the REAL provider sends exactly what the
official Gnani API expects, against a local stub Gnani server.

Why a stub: this sandbox blocks outbound HTTPS POSTs (verified 12 Nov
2026 — GETs work, every POST hangs, incl. to known-good endpoints),
so the true live smoke test must run from the deployed server. This
suite is the next-best proof: the stub validates the exact request
shapes the official gnani-vachana 0.9.0 SDK sends, and the full
/api/voice + /api/ask flow runs end-to-end through the real provider
code pointed at the stub via GNANI_API_BASE_URL.

The stub asserts:
  STT: multipart file field `audio_file`, form fields `language_code`,
       `format`, `model`; returns {success, transcript,
       detected_language_code} like the real API.
  TTS: JSON {text, model, voice, language, speed, audio_config{...}};
       returns wav bytes.
"""
import base64
import importlib
import json
import os
import sys
import threading
import unittest
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import bolopadhai.config as config
import bolopadhai.gnani_client as gc

STUB_TRANSCRIPT = "Thermodynamics ka second law samjhao"
STUB_WAV = (b"RIFF" + (36).to_bytes(4, "little") + b"WAVEfmt "
            + (16).to_bytes(4, "little") + (1).to_bytes(2, "little")
            + (1).to_bytes(2, "little") + (16000).to_bytes(4, "little")
            + (32000).to_bytes(4, "little") + (2).to_bytes(2, "little")
            + (16).to_bytes(2, "little") + b"data"
            + (0).to_bytes(4, "little"))
SEEN = {"stt": [], "tts": []}


class StubGnani(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, body, ctype="application/json"):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(n) if n else b""
        if self.path == "/stt/v3":
            SEEN["stt"].append(raw)
            # Exact shape checks — the real API's SDK sends these.
            assert b'name="audio_file"' in raw, "STT file field must be audio_file"
            assert b'name="language_code"' in raw, "STT needs language_code"
            assert b"indic-auto" in raw, "STT language_code must be indic-auto"
            assert b'name="format"' in raw, "STT needs format"
            assert b"transliterate" in raw, "STT format must be transliterate"
            assert b"prisma-v3.0" in raw, "STT model must be prisma-v3.0"
            assert self.headers.get("X-API-Key-ID") == "stub-key"
            return self._send(200, json.dumps({
                "success": True, "request_id": "stub-1",
                "transcript": STUB_TRANSCRIPT,
                "detected_language_code": "hi-IN",
                "model": "prisma-v3.0"}).encode())
        if self.path == "/api/v1/tts/inference":
            payload = json.loads(raw.decode())
            SEEN["tts"].append(payload)
            assert payload["model"] == "timbre-v3.0", payload
            assert payload["voice"] == "Avinash", payload
            assert payload["language"] == "auto", payload
            assert payload["speed"] == 1.0, payload
            ac = payload["audio_config"]
            assert ac["container"] == "wav" and ac["encoding"] == "linear_pcm", ac
            assert ac["sample_rate"] == 48000 and ac["sample_width"] == 2, ac
            assert self.headers.get("X-API-Key-ID") == "stub-key"
            return self._send(200, STUB_WAV, "audio/wav")
        return self._send(404, b'{"error": "no such stub route"}')


def _req(port, method, path, body=None, headers=None):
    req = urllib.request.Request(f"http://127.0.0.1:{port}{path}",
                                 data=body, headers=headers or {}, method=method)
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


class TestLiveShape(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stub = ThreadingHTTPServer(("127.0.0.1", 0), StubGnani)
        cls.stub_port = cls.stub.server_address[1]
        cls.stub_t = threading.Thread(target=cls.stub.serve_forever, daemon=True)
        cls.stub_t.start()
        cls._old_env = {k: os.environ.get(k) for k in
                        ("GNANI_PROVIDER", "GNANI_API_KEY", "GNANI_API_BASE_URL")}
        os.environ["GNANI_PROVIDER"] = "real"
        os.environ["GNANI_API_KEY"] = "stub-key"
        os.environ["GNANI_API_BASE_URL"] = f"http://127.0.0.1:{cls.stub_port}"
        importlib.reload(config)
        importlib.reload(gc)
        import server as srv
        importlib.reload(srv)
        cls.srv_mod = srv
        cls.app = ThreadingHTTPServer(("127.0.0.1", 0), srv.Handler)
        cls.port = cls.app.server_address[1]
        cls.app_t = threading.Thread(target=cls.app.serve_forever, daemon=True)
        cls.app_t.start()

    @classmethod
    def tearDownClass(cls):
        cls.app.shutdown(); cls.app.server_close()
        cls.stub.shutdown(); cls.stub.server_close()
        for k, v in cls._old_env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        importlib.reload(config)
        importlib.reload(gc)
        importlib.reload(cls.srv_mod)

    def setUp(self):
        self._seen_stt = len(SEEN["stt"])
        self._seen_tts = len(SEEN["tts"])

    def test_provider_is_real(self):
        self.assertEqual(gc.get_provider().name, "real")

    def test_voice_round_trip_via_stub(self):
        # Minimal valid wav (44-byte header, no samples) as the "recording".
        boundary = "----live-shape"
        body = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"audio\"; "
                f"filename=\"recording.wav\"\r\nContent-Type: audio/wav\r\n\r\n"
                ).encode() + STUB_WAV + f"\r\n--{boundary}--\r\n".encode()
        s, b = _req(self.port, "POST", "/api/voice", body,
                    {"Content-Type": f"multipart/form-data; boundary={boundary}"})
        j = json.loads(b)
        self.assertEqual(s, 200, b[:400])
        self.assertTrue(j["ok"], j)
        self.assertEqual(j["question"], STUB_TRANSCRIPT)
        self.assertTrue(j["grounded"])
        self.assertEqual(j["stt"]["detected_language"], "hi-IN")
        self.assertTrue(j["tts"]["audio_available"])
        self.assertEqual(base64.b64decode(j["tts"]["audio_b64"]), STUB_WAV)
        self.assertEqual(j["tts"]["model"], "timbre-v3.0")
        self.assertEqual(len(SEEN["stt"]) - self._seen_stt, 1)
        self.assertEqual(len(SEEN["tts"]) - self._seen_tts, 1)

    def test_ask_returns_real_tts_audio(self):
        s, b = _req(self.port, "POST", "/api/ask",
                    json.dumps({"question": "OOP ke 4 pillars samjhao"}).encode(),
                    {"Content-Type": "application/json"})
        j = json.loads(b)
        self.assertEqual(s, 200)
        self.assertTrue(j["ok"])
        self.assertTrue(j["tts"]["audio_available"])
        self.assertEqual(j["tts"]["voice"], "Avinash")

    def test_health_reports_live_models(self):
        s, b = _req(self.port, "GET", "/api/health")
        j = json.loads(b)
        self.assertEqual(j["provider"]["provider"], "real")
        self.assertEqual(j["stt_model"], "prisma-v3.0")
        self.assertEqual(j["tts_model"], "timbre-v3.0")
        self.assertIn("no public Evon endpoint", j["evon"])


if __name__ == "__main__":
    unittest.main()
