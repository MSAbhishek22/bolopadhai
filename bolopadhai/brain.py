"""Brain: detect the user's mix (Hinglish / Hindi / English), route the
doubt to the knowledge bank, and shape a spoken-style Hinglish reply.

This is NOT a Gnani model — it is the local stand-in until Evon v3.3
is wired (see gnani_client.py). The response always says so.
"""
import re

from .knowledge import FALLBACK, find_answer

HINGLISH_WORDS = {
    "kya", "kaise", "kyu", "kyun", "batao", "samjhao", "matlab", "hai",
    "hain", "mein", "mera", "meri", "mujhe", "karo", "karna", "yeh",
    "woh", "aur", "nahi", "bhi", "ka", "ki", "ke", "se", "ko", "pe",
}
DEVANAGARI = re.compile(r"[\u0900-\u097f]")


def detect_mix(text):
    """Return 'hinglish' | 'hindi' | 'english'. Hinglish = Roman + Hindi words."""
    t = (text or "").strip()
    if not t:
        return "english"
    if DEVANAGARI.search(t):
        return "hindi"
    words = set(re.findall(r"[a-z]+", t.lower()))
    if words & HINGLISH_WORDS:
        return "hinglish"
    return "english"


def answer_doubt(question, provider_name="mock"):
    """Answer a doubt. Returns a dict the API + UI render verbatim."""
    q = (question or "").strip()
    if not q:
        return {"ok": False, "error": "Empty doubt — kuch poochho to sahi!"}
    if len(q) > 1000:
        return {"ok": False, "error": "Doubt bahut lamba hai (1000 chars max)."}
    mix = detect_mix(q)
    found = find_answer(q)
    if found:
        answer = found
        source = "local-knowledge"
        grounded = True
    else:
        answer = FALLBACK
        source = "local-knowledge-fallback"
        grounded = False
    # Spoken style: short opener in the user's mix, then the answer.
    opener = {
        "hinglish": "Sun lo, short mein samjhata hoon. ",
        "hindi": "Suniye, short mein samjhata hoon. ",
        "english": "Here's the short version. ",
    }[mix]
    return {
        "ok": True,
        "question": q,
        "mix": mix,
        "answer": opener + answer,
        "source": source,
        "grounded": grounded,
        # Honest labelling — never claim this came from Evon/Prisma/Timbre.
        # Evon v3.3 has NO public REST endpoint (confirmed on console +
        # docs + SDK), so answers come from the local notes bank.
        "reasoning_model": "local-knowledge-bank (Evon has no public API endpoint)",
        "provider": provider_name,
        "speak_lang": "hi-IN" if mix in ("hinglish", "hindi") else "en-IN",
    }
