import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bolopadhai.brain import answer_doubt, detect_mix


class TestBrain(unittest.TestCase):
    def test_detect_hinglish(self):
        self.assertEqual(detect_mix("Thermodynamics ka second law samjhao"), "hinglish")

    def test_detect_hindi_devanagari(self):
        self.assertEqual(detect_mix("दूसरा नियम क्या है?"), "hindi")

    def test_detect_english(self):
        self.assertEqual(detect_mix("What is normalization in DBMS?"), "english")

    def test_grounded_answer(self):
        r = answer_doubt("Thermodynamics ka second law samjhao")
        self.assertTrue(r["ok"]); self.assertTrue(r["grounded"])
        self.assertIn("entropy", r["answer"].lower())
        self.assertEqual(r["source"], "local-knowledge")

    def test_fallback_is_honest(self):
        r = answer_doubt("quantum chromodynamics ka lattice gauge samjhao")
        self.assertTrue(r["ok"]); self.assertFalse(r["grounded"])
        self.assertIn("local notes", r["answer"])

    def test_empty_rejected(self):
        self.assertFalse(answer_doubt("   ")["ok"])

    def test_too_long_rejected(self):
        self.assertFalse(answer_doubt("x" * 1001)["ok"])


if __name__ == "__main__":
    unittest.main()
