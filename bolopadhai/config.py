"""Config for BoloPadhai — env only, never hard-code a key.

Provider selection:
  GNANI_PROVIDER=mock   (default; no key needed, runs end-to-end today)
  GNANI_PROVIDER=real   (requires GNANI_API_KEY; see API_WIRING.md)

Defaults (verified 12 Nov 2026 against the official gnani-vachana
0.9.0 SDK): Prisma v3.0 STT with `indic-auto` language detection and
`transliterate` output (Hinglish stays in Roman letters, matching the
knowledge bank + UI), Timbre v3.0 TTS, voice Avinash (v3.0 default),
language `auto` so Timbre handles code-mixed Hinglish.
"""
import os

BASE_URL = os.environ.get("GNANI_API_BASE_URL", "https://api.vachana.ai").rstrip("/")
API_KEY = os.environ.get("GNANI_API_KEY", "").strip()
PROVIDER = os.environ.get("GNANI_PROVIDER", "mock").strip().lower()
STT_MODEL = os.environ.get("GNANI_STT_MODEL", "prisma-v3.0")
TTS_MODEL = os.environ.get("GNANI_TTS_MODEL", "timbre-v3.0")
# STT: BCP-47 code, or "indic-auto" with prisma-v3.0 (model detects it).
DEFAULT_STT_LANG = os.environ.get("GNANI_STT_LANG", "indic-auto")
# STT output style for prisma-v3.0: verbatim | transcribe | codemix |
# transliterate. Transliterate writes Hinglish in Roman letters.
STT_FORMAT = os.environ.get("GNANI_STT_FORMAT", "transliterate")
# TTS: one of auto, hi-IN, en-IN, ta-IN, te-IN, kn-IN, ml-IN, mr-IN,
# bn-IN, gu-IN, pa-IN. "auto" handles code-mixed Hinglish.
DEFAULT_TTS_LANG = os.environ.get("GNANI_TTS_LANG", "auto")
# Voice is REQUIRED by the Timbre API. Avinash = timbre-v3.0 default.
TTS_VOICE = os.environ.get("GNANI_TTS_VOICE", "Avinash")

APP_NAME = "BoloPadhai"
APP_TAGLINE = "Bolke padho — Hinglish mein doubt poochho, awaaz mein jawab pao."
