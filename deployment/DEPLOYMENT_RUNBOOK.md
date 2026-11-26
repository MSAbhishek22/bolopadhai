# Deployment Runbook — BoloPadhai

**Hosting:** Render, web service `bolopadhai`, `plan: free`, `env: python`
against `render.yaml` and `server.py`. No live URL exists yet — do not
claim one until §3 passes.

> - Free tier only. **STOP AT ONCE if Render asks for a card.**
> - This runbook does NOT authorise creating a Render account, a
>   GitHub repo, or a Gnani key on anyone's behalf without the user.
> - The Gnani API key is set in the Render dashboard as an env var
>   (name only: `GNANI_API_KEY`). Its value is NEVER written in this
>   repo, in this runbook, or in chat. The key to use is the
>   "bolopadhai" key from the Gnani console (ending …72dbf20c).

## 1. Architecture

| Item | Value |
|---|---|
| Hosting | Render web service `bolopadhai`, `plan: free` |
| Runtime | Python 3.12, stdlib only — no build step, no dependencies |
| Start | `python3 server.py` — binds `0.0.0.0:$PORT` (Render supplies `$PORT`) |
| Code | `server.py` + `bolopadhai/` + `public/` in repo `MSAbhishek22/bolopadhai` |
| Storage | Local JSONL `data/history.jsonl` on Render's ephemeral disk. Consequence: history resets on restart/redeploy — intentional for a demo (no user accounts, no PII beyond typed doubts). |
| Secrets | `GNANI_API_KEY` (Render env var, `sync: false` in render.yaml — set it in the dashboard, never in the file) |
| Config | `GNANI_PROVIDER=real`, STT `prisma-v3.0` / `indic-auto` / `transliterate`, TTS `timbre-v3.0` / voice `Avinash` / language `auto` |

## 2. Deploy (browser — Render signup + service creation)

1. **Render signup (user).** Sign up at Render and link the GitHub
   repo `MSAbhishek22/bolopadhai`. STOP AT ONCE if Render asks for a
   card or any payment method.
2. **Create the service from `render.yaml`.** Service name
   `bolopadhai`, type web, env python. `render.yaml` does NOT set
   `GNANI_API_KEY` — set it in the Render dashboard (Environment tab)
   from the Gnani console key, then "Save Changes" (triggers a
   redeploy). Without the key the app still boots in MOCK mode
   (`GNANI_PROVIDER` defaults to `mock` unless set to `real` — the
   yaml sets `real`, so a missing key makes `/api/health` report
   `provider.ok: false`; that is the honest signal, not a silent
   fallback).
3. **Wait for the deploy** (first build ~1–2 min; stdlib only, no
   install step). Note the public URL: `https://bolopadhai.onrender.com`
   (confirm the exact host in the dashboard — do not guess it).
4. **Render free-tier note:** the service spins down after ~15 min of
   inactivity; first load after idle takes ~30–60 s (cold start).
   That is acceptable for the demo video — open the URL once, wait
   for it to wake, then record.

## 3. Live verification checklist (all on the live Render URL, in order)

1. `GET /` → 200, BoloPadhai home renders, no console errors.
2. `GET /api/health` → `provider.provider: "real"`,
   `provider.ok: true`, `stt_model: "prisma-v3.0"`,
   `tts_model: "timbre-v3.0"`.
3. `POST /api/ask` `{"question": "DBMS mein normalization kya hota hai?"}` →
   200, `ok: true`, `mix: "hinglish"`, `grounded: true`,
   `tts.audio_available: true`, `tts.audio_b64` non-empty (real
   Timbre wav). **This is the first real Timbre call — note the
   Gnani console usage before/after.**
4. `POST /api/voice` with a short Hinglish `.wav` (≤30 s, e.g. the
   Timbre-generated question clip) → 200, `ok: true`, non-empty
   `stt.text` (real Prisma transcript), `stt.detected_language`
   present, answer + Timbre audio. **This is the first real Prisma
   call — note the console usage.**
5. In the browser: tap 🎙️, speak a Hinglish doubt, confirm the
   transcript appears and the spoken answer plays; drag the Doubt
   Galaxy; tap a topic; check History grows.
6. Mobile viewport 390px: no horizontal overflow.
7. Check the Gnani console (app.gnani.ai → usage/balance): record
   the credits consumed by steps 3–4 and the remaining balance
   (started 5,000/5,000 on 12 Nov). The demo + judging traffic must
   stay inside the balance — short doubts only.

## 4. The live smoke test could NOT run from the dev sandbox

Verified 12 Nov 2026: this sandbox blocks outbound HTTPS POSTs
(GETs work; every POST hangs — curl, urllib, Chromium page fetch
and APIRequest, direct/proxied/relayed, to allowlisted hosts
incl. api.vachana.ai and the known-good Verity endpoint). Direct TCP
is blocked entirely. So the real Prisma + Timbre round-trip was
proven only up to the wire: request shapes verified against the
official `gnani-vachana` 0.9.0 SDK source and exercised end-to-end
against a local stub Gnani server (27/27 tests, incl.
tests/test_live_shape.py). Steps 3–4 above ARE the live smoke test —
run them from the deployed server, whose network is not sandboxed.
If step 3 or 4 returns 401/403: the key is wrong or not activated —
stop, re-check the console, do not retry in a loop. If 429: stop —
credits/rate limit hit; report it.

## 5. Rollback

In the Render dashboard → service → "Deploys": redeploy the previous
commit. The repo is the source of truth; a future push to `main`
auto-deploys (Render GitHub integration).

## 6. Env vars (names only — never values)

| Name | Value / source |
|---|---|
| `PORT` | Supplied by Render |
| `PYTHON_VERSION` | `3.12.0` (render.yaml) |
| `GNANI_PROVIDER` | `real` (render.yaml) |
| `GNANI_API_KEY` | Render dashboard env var (Gnani console key) |
| `GNANI_STT_MODEL` | `prisma-v3.0` |
| `GNANI_TTS_MODEL` | `timbre-v3.0` |
| `GNANI_STT_LANG` | `indic-auto` |
| `GNANI_STT_FORMAT` | `transliterate` |
| `GNANI_TTS_LANG` | `auto` |
| `GNANI_TTS_VOICE` | `Avinash` |

## 7. Open items (fill after deploy)

- [ ] Live URL (exact host from the dashboard)
- [ ] Deployed commit SHA → deployment/RELEASE_MANIFEST.json
- [ ] Live smoke test results + credits consumed (§3 steps 3–4, 7)
- [ ] Demo video recorded from the live URL + YouTube link
- [ ] Public X/LinkedIn post link(s) + challenge form confirmation
