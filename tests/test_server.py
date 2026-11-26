import json, os, sys, threading, unittest, urllib.request
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from http.server import ThreadingHTTPServer
from server import Handler


def _req(port, method, path, body=None, headers=None):
    req = urllib.request.Request(f"http://127.0.0.1:{port}{path}",
                                 data=body, headers=headers or {}, method=method)
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


class TestServer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.port = cls.srv.server_address[1]
        cls.t = threading.Thread(target=cls.srv.serve_forever, daemon=True)
        cls.t.start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown(); cls.srv.server_close()

    def test_health(self):
        s, b = _req(self.port, "GET", "/api/health")
        j = json.loads(b)
        self.assertEqual(s, 200); self.assertEqual(j["app"], "BoloPadhai")
        self.assertEqual(j["provider"]["provider"], "mock")

    def test_index_served(self):
        s, b = _req(self.port, "GET", "/")
        self.assertEqual(s, 200); self.assertIn(b"BoloPadhai", b)

    def test_ask_grounded(self):
        s, b = _req(self.port, "POST", "/api/ask",
                    json.dumps({"question": "DBMS mein normalization kya hota hai?"}).encode(),
                    {"Content-Type": "application/json"})
        j = json.loads(b)
        self.assertEqual(s, 200); self.assertTrue(j["ok"])
        self.assertEqual(j["mix"], "hinglish"); self.assertTrue(j["grounded"])
        self.assertIn("tts", j); self.assertFalse(j["tts"]["audio_available"])

    def test_ask_empty_400(self):
        s, _ = _req(self.port, "POST", "/api/ask",
                    json.dumps({"question": "  "}).encode(),
                    {"Content-Type": "application/json"})
        self.assertEqual(s, 400)

    def test_voice_mock_honest(self):
        boundary = "----test-boundary"
        body = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"audio\"; "
                f"filename=\"recording.webm\"\r\nContent-Type: audio/webm\r\n\r\n"
                ).encode() + b"fake-audio" + f"\r\n--{boundary}--\r\n".encode()
        s, b = _req(self.port, "POST", "/api/voice", body,
                    {"Content-Type": f"multipart/form-data; boundary={boundary}"})
        j = json.loads(b)
        self.assertEqual(s, 200); self.assertFalse(j["ok"])
        self.assertIn("MOCK", j["stt"]["mock_note"])

    def test_history(self):
        s, b = _req(self.port, "GET", "/api/history")
        self.assertEqual(s, 200); self.assertIn("history", json.loads(b))


if __name__ == "__main__":
    unittest.main()
