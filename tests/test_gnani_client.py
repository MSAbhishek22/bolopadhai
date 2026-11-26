import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bolopadhai.gnani_client import GnaniError, MockProvider, RealGnaniProvider, get_provider


class TestMock(unittest.TestCase):
    def test_transcribe_is_labelled_mock(self):
        r = MockProvider().transcribe(b"fake-audio-bytes", "recording.webm")
        self.assertTrue(r["is_mock"]); self.assertEqual(r["text"], "")
        self.assertIn("MOCK", r["mock_note"])

    def test_transcribe_empty_rejected(self):
        with self.assertRaises(GnaniError):
            MockProvider().transcribe(b"")

    def test_tts_no_audio_but_labelled(self):
        r = MockProvider().synthesize("hello")
        self.assertFalse(r["audio_available"]); self.assertIsNone(r["audio_b64"])
        self.assertIn("MOCK", r["mock_note"])

    def test_reason_not_faked(self):
        with self.assertRaises(NotImplementedError):
            MockProvider().reason("why?")


class TestReal(unittest.TestCase):
    def test_no_key_raises(self):
        with self.assertRaises(GnaniError):
            RealGnaniProvider(api_key="")

    def test_evon_endpoint_not_invented(self):
        p = RealGnaniProvider(api_key="test-key-that-is-not-real")
        with self.assertRaises(NotImplementedError) as ctx:
            p.reason("why?")
        self.assertIn("no public REST endpoint", str(ctx.exception))

    def test_factory_defaults_to_mock(self):
        self.assertEqual(get_provider().name, "mock")


class TestRealRequestShapes(unittest.TestCase):
    """The exact wire shapes the official SDK sends (verified from the
    gnani-vachana 0.9.0 source). _post is stubbed; nothing hits the net."""

    def _provider(self):
        p = RealGnaniProvider(api_key="test-key-that-is-not-real")
        self.captured = {}
        def fake_post(path, data, content_type):
            self.captured = {"path": path, "data": data, "ctype": content_type}
            if path == "/stt/v3":
                return 200, (b'{"success": true, "transcript": '
                             b'"Thermodynamics ka second law samjhao", '
                             b'"detected_language_code": "hi-IN"}')
            return 200, b"RIFFfake-wav-bytes"
        p._post = fake_post
        return p

    def test_stt_sends_audio_file_plus_language_code_format_model(self):
        p = self._provider()
        r = p.transcribe(b"fake-wav", "recording.wav")
        c = self.captured
        self.assertEqual(c["path"], "/stt/v3")
        self.assertIn(b'name="audio_file"', c["data"])
        self.assertNotIn(b'name="audio";', c["data"])
        self.assertIn(b"indic-auto", c["data"])
        self.assertIn(b"transliterate", c["data"])
        self.assertIn(b"prisma-v3.0", c["data"])
        self.assertEqual(r["text"], "Thermodynamics ka second law samjhao")
        self.assertEqual(r["detected_language"], "hi-IN")
        self.assertTrue(r["success"])

    def test_tts_sends_voice_audio_config_language_speed(self):
        import json as _json
        p = self._provider()
        r = p.synthesize("hello")
        body = _json.loads(self.captured["data"].decode())
        self.assertEqual(body["model"], "timbre-v3.0")
        self.assertEqual(body["voice"], "Avinash")
        self.assertEqual(body["language"], "auto")
        self.assertEqual(body["speed"], 1.0)
        self.assertEqual(body["audio_config"]["container"], "wav")
        self.assertEqual(body["audio_config"]["encoding"], "linear_pcm")
        self.assertTrue(r["audio_available"])

    def test_reason_still_refuses_to_invent_evon(self):
        p = self._provider()
        with self.assertRaises(NotImplementedError) as ctx:
            p.reason("why?")
        self.assertIn("no public REST endpoint", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
