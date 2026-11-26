# Interaction Inventory — BoloPadhai

**Date:** 12 Nov 2026 · **Evidence:** 27/27 unit+integration tests
(`python3 -m unittest discover -s tests`) + Playwright UI QA
(`qa/qa_run.py`, desktop 1280px + mobile 390px, zero console errors
after the favicon fix). Local server: mock mode + real-provider
against a stub Gnani server (tests/test_live_shape.py).

| # | Page / component | User action | Expected behaviour | Implementation / evidence | Status |
|---|---|---|---|---|---|
| 1 | Header — status line | Page load | Shows provider, STT/TTS models, Evon note | `GET /api/health` → `#status`; QA screenshot desktop-answer.png | PASS |
| 2 | Ask card — mic button | Tap → speak → tap to stop | Records audio, POSTs `/api/voice`, shows transcript + answer + spoken reply | MediaRecorder (mp4/m4a preferred, webm fallback + server ffmpeg transcode); mock path tested (test_server.test_voice_mock_honest); real path tested vs stub (test_live_shape) | PASS (mock + stub); LIVE voice path needs the deployed smoke test — see note |
| 3 | Ask card — text input | Type doubt + Enter / Poochho | POSTs `/api/ask`, shows grounded answer + labels | `test_ask_grounded`; Playwright QA: typed "DBMS mein normalization..." → hinglish badge + answer | PASS |
| 4 | Ask card — sample chips (4) | Tap | Fills box + asks that doubt | `data-q` buttons → `ask()`; QA verified via galaxy path; same handler | PASS |
| 5 | Doubt Galaxy — ring | Drag left/right | Ring rotates (rotateY), stops auto-spin after first touch | Playwright QA: rotateY −11.52° → 58.48° after drag | PASS |
| 6 | Doubt Galaxy — topic chip | Tap front topic | Asks that topic's doubt | Playwright QA: synthetic + real pointer click on front chip both asked ("Newton ke laws...") | PASS |
| 7 | Answer card — Jawab Suno | Tap | Reads answer aloud (Timbre audio when live; browser voice stand-in when mock, labelled) | `speakBrowser()` + `playBase64()`; TTS note text verified in QA | PASS |
| 8 | Answer card — Roko | Tap | Stops browser-voice speech | `speechSynthesis.cancel()` | PASS |
| 9 | History | After each turn | New turn appended, last 20 shown | `GET /api/history`; QA: 15 items after repeated runs | PASS |
| 10 | Footer — mode line | Page load | Honest mode text (MOCK vs LIVE) + Evon note | `#modeLine` from `/api/health`; QA verified both strings | PASS |
| 11 | Empty question | Submit empty | 400 + Hinglish error, no crash | `test_ask_empty_400` | PASS |
| 12 | Oversized audio (>10 MB) | Upload | 413 + plain error | server.py guard | PASS (code; not exercised in UI QA) |
| 13 | Unknown doubt | Ask off-bank topic | Honest "not in my notes" fallback, never invented | `test_fallback_is_honest`; FALLBACK lists the 6 topics | PASS |

**Note — LIVE voice path:** the real Prisma STT + Timbre TTS calls are
wired (request shapes proven vs the official SDK + a stub server),
but the live round-trip could NOT be executed from this sandbox:
outbound HTTPS POSTs hang (verified 12 Nov 2026 across curl, urllib,
Chromium page fetch and APIRequest — GETs work, every POST stalls,
incl. to known-good endpoints). The live smoke test must run from the
deployed Render server (its network is not sandboxed): POST
`/api/voice` with a short Hinglish clip and POST `/api/ask`, then
check the Gnani console usage. See deployment/DEPLOYMENT_RUNBOOK.md
§4. Do NOT mark item 2 LIVE until that runs.
