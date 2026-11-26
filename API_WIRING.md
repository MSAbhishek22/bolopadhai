# API Wiring — BoloPadhai × Gnani AI

**Status 12 Nov 2026, ~06:00 IST: WIRED (code) — live smoke test
pending.** The key was issued (console verified 12 Nov 04:43 IST;
credits 5,000/5,000 unused). Request shapes were verified against the
official `gnani-vachana` 0.9.0 SDK source on PyPI and exercised
end-to-end against a local stub Gnani server (27/27 tests, incl.
`tests/test_live_shape.py`). **No key value is in this repo, and none
was invented** — the key lives only in the deploy env var.

## 1. Obtain the key + credits — DONE

1. Gnani console: **https://app.gnani.ai** — account created, key
   issued ("bolopadhai" key, ending …72dbf20c).
2. Programme credits confirmed in the console: **5,000/5,000 unused**
   (12 Nov 04:43 IST).
3. The key goes **only** in the environment, never in a file that
   gets committed:
   ```bash
   export GNANI_API_KEY="<paste here>"
   export GNANI_PROVIDER=real
   ```
   (`.env` is git-ignored; `.env.example` shows the shape with an
   empty key. On Render it is a dashboard env var — see
   `deployment/DEPLOYMENT_RUNBOOK.md`.)

## 2. Endpoint list (verified 12 Nov 2026 vs the official SDK source)

Base URL: **`https://api.vachana.ai`**. Auth on every call: header
**`X-API-Key-ID: <api-key>`** (single header only; older
`X-Organization-ID` / `X-API-User-ID` headers are removed).

| Use | Method + path | Model / notes |
|---|---|---|
| STT (file) | `POST /stt/v3` | **Prisma v3.0**. Multipart: file field **`audio_file`**, form fields **`language_code`** (use `indic-auto` — model detects the language), **`format`** (`transliterate` keeps Hinglish in Roman letters; also `verbatim` / `transcribe` / `codemix`), **`model`**. Optional prisma-v3.0 context: `keywords` (JSON array ≤200), `topic`, `previous_text`, `speaker_names`. Audio ≤30 s. Supported extensions: `.wav .mp3 .flac .ogg .m4a .aac` — **`.webm` is NOT accepted** (browser records `audio/mp4` instead; server transcodes webm→wav with ffmpeg when available). Response JSON: `success`, `request_id`, `transcript`, `detected_language_code`, `truncated`. |
| STT (stream) | `wss://api.vachana.ai/stt/v3/stream` | Real-time, VAD. **Not implemented** — stdlib has no WebSocket client. |
| TTS (single) | `POST /api/v1/tts/inference` | **Timbre v3.0**, voice **Avinash** (v3.0 default). JSON `{text, model, voice (REQUIRED), language, speed, audio_config {sample_rate: 48000, encoding: "linear_pcm", num_channels: 1, sample_width: 2, container: "wav"}}`. `language` must be one of `auto, hi-IN, en-IN, ta-IN, te-IN, kn-IN, ml-IN, mr-IN, bn-IN, gu-IN, pa-IN` — bare `"hi"` is NOT accepted; `"auto"` handles code-mixed Hinglish. `speed` 0.85–1.15. Returns audio bytes (wav); an error is JSON with `error`/`detail`. |
| TTS (stream) | `POST /api/v1/tts/sse` | Timbre, SSE chunked audio. Not implemented — the single-response endpoint is enough for the demo. |
| Reasoning | **Evon v3.3 — NO endpoint exists** | See §3. Do not guess a URL. |

Implemented in `bolopadhai/gnani_client.py:RealGnaniProvider` exactly
as above. The earlier scaffold draft had three wrong shapes (STT
field `audio` instead of `audio_file`, form field `language` instead
of `language_code`, TTS without `voice`/`audio_config` and language
`"hi"`); all three were fixed 12 Nov 2026 after reading the SDK.

## 3. Evon v3.3 — CLOSED: no public endpoint exists

Checked 12 Nov 2026 on the Gnani console, docs.gnani.ai, the
official `gnani-vachana` SDK (0.9.0) and the challenge FAQ: **there
is no public REST endpoint, request shape, or SDK method for Evon
v3.3.** `RealGnaniProvider.reason()` raises `NotImplementedError`
with that fact. Answers come from `bolopadhai/knowledge.py` and are
labelled `local-knowledge` in every response and in the UI. **The
demo video and the submission must not claim Evon answered anything.**

## 4. Config (the whole swap)

```bash
export GNANI_PROVIDER=real
export GNANI_API_KEY="<real key>"
# defaults already correct for the challenge:
export GNANI_STT_MODEL=prisma-v3.0
export GNANI_TTS_MODEL=timbre-v3.0
export GNANI_STT_LANG=indic-auto
export GNANI_STT_FORMAT=transliterate
export GNANI_TTS_LANG=auto
export GNANI_TTS_VOICE=Avinash
python3 server.py
```

No code change. Verify with: `curl localhost:8000/api/health` (must
show `"provider": "real"`, no key in the output), then one real voice
round-trip and note the credit cost.

## 5. Smoke test — BLOCKED in the dev sandbox, run from the deployed server

Verified 12 Nov 2026: this sandbox blocks outbound HTTPS POSTs
(GETs work; every POST hangs — curl, urllib, Chromium page fetch and
APIRequest, direct/proxied/relayed, to allowlisted hosts incl.
api.vachana.ai and the known-good Verity endpoint; direct TCP is
blocked entirely). So the live round-trip could NOT be executed here.
Run it from the deployed Render server instead — its network is not
sandboxed. Full steps: `deployment/DEPLOYMENT_RUNBOOK.md` §3–§4.

1. `POST /api/ask` with a typed Hinglish doubt — expect a real
   Timbre `audio_b64` in the response.
2. `POST /api/voice` with a short recorded `.wav` — expect a
   non-empty real transcript from Prisma.
3. Record the credit balance before/after in the console and write
   it in the README status section + `deployment/RELEASE_MANIFEST.json`.
4. If either call returns 401/403: the key is wrong or not yet
   activated — stop, do not retry in a loop, and re-check the console.
   If it returns 429: stop — credits/rate limit hit; report it, do
   not hammer the API.

What IS proven without the live network: the exact request shapes
(`tests/test_live_shape.py` — stub server asserts `audio_file` /
`language_code` / `format` / `model` and the TTS JSON incl. `voice` +
`audio_config`), and the full `/api/voice` + `/api/ask` flow through
the real provider code pointed at the stub.
