# Submission Pack — BoloPadhai (Great Indian AI Internship Challenge)

**Deadline: Sun 15 Nov 2026, 18:00 IST · Solo · Free-only, no card.**
**Submission form:** https://forms.cloud.microsoft/r/dfFShbp7W7
(Microsoft Forms; also "sent to your email" per the challenge page —
check Gmail from Team Gnani AI if this link ever fails.)

## 1. Project details (for the form)

- **Project title:** BoloPadhai — Bolke Padho
- **Problem:** Tier-2/3 college students ask study doubts in Hinglish
  (Roman Hindi + English mixed in one sentence), but English-only AI
  tutors don't speak their language — so the doubt never gets asked.
- **Who will use it:** BTech / degree students in Tier-2/3 towns
  (the builder is one: Shobhit University, Meerut, BTech CSE 7th sem),
  studying on phones, late at night, on patchy data.
- **Gnani AI models / APIs used:**
  - **Prisma v3.0** (Speech-to-Text) — `POST /stt/v3`,
    `language_code=indic-auto`, `format=transliterate` (Hinglish
    stays in Roman letters), real transcript of the spoken doubt.
  - **Timbre v3.0** (Text-to-Speech) — `POST /api/v1/tts/inference`,
    voice Avinash, language `auto`, speaks the Hinglish answer back.
  - **Evon v3.3: NOT used — it has no public API endpoint.**
    Gnani's own FAQ says "Evon v3.3 isn't on the API platform yet."
    Answers come from a small, clearly-labelled local notes bank
    (6 grounded topics). Every answer carries
    `source: local-knowledge` on screen. No fake LLM claim anywhere.
- **Each member's contribution (solo):** M S Abhishek — everything:
  concept, design, Python stdlib server, Gnani API wiring (shapes
  verified against the official SDK), Doubt Galaxy 3D, tests, deploy,
  demo video.
- **Live app:** TBD — `https://bolopadhai.onrender.com`
  (exact host from the Render dashboard after deploy)
- **Repo:** https://github.com/MSAbhishek22/bolopadhai
- **Demo video:** TBD — YouTube PUBLIC link after upload
- **Nominated post(s):** TBD — X and/or LinkedIn link(s) after posting

**Award categories this entry targets:** Mixed Vibes (code-mixed
Hinglish voice), Solo Ninja (solo build), Small Town Big Build
(Tier-2/3 Meerut), Demo Day Drop (60-second demo video).

## 2. Written project explanation (paste into the form)

> BoloPadhai is a Hinglish voice study companion for Tier-2/3
> students. You speak a doubt the way you'd ask a friend — "Thermodynamics
> ka second law samjhao, example ke saath" — Prisma v3.0 transcribes
> it, a clearly-labelled local notes bank answers it in short spoken
> Hinglish, and Timbre v3.0 speaks the answer back. A CSS-3D "Doubt
> Galaxy" shows the six topics the notes bank covers; drag it, tap a
> topic, and the answer plays. Anything outside those six topics gets
> an honest "not in my notes" instead of an invented answer.
>
> Why it matters: English-only tutors don't speak the way Tier-2/3
> students actually think. The whole interaction is Hinglish — the
> question, the answer, and the voice that speaks it — on Indian
> voice models, under "Build Sovereign AI for India".
>
> Honest note: Evon v3.3 has no public API endpoint (Gnani's FAQ
> confirms this), so the reasoning layer is a grounded local notes
> bank, labelled on every answer. The voice loop itself — Prisma
> hearing, Timbre speaking — is fully live on Gnani's APIs.

## 3. Public post — X (keep under 280 chars; verify at posting time)

> BoloPadhai 🎙️ — a Hinglish voice study companion for Tier-2/3 students. Speak a doubt, get a spoken Hinglish answer back. Built solo on @GnaniAI Prisma v3.0 (STT) + Timbre v3.0 (TTS). Live: <LIVE_URL> 🎥 <YOUTUBE_URL> #GreatIndianAIInternshipChallenge #GnaniAI

## 4. Public post — LinkedIn (longer)

> BoloPadhai 🎙️ — Bolke Padho.
>
> Tier-2/3 ke students apne doubts Hinglish mein poochhte hain — Roman
> Hindi + English, ek hi sentence mein. English-only AI tutors unki
> bhasha nahi bolte, to doubt poochha hi nahi jata.
>
> BoloPadhai isko badalta hai: bolo apna doubt, Prisma v3.0 sunta hai,
> Timbre v3.0 Hinglish mein jawab bolke sunata hai. Doubt Galaxy mein
> 6 topics hain — ghumao, tap karo, suno. Jo notes mein nahi hai,
> uska saaf "not in my notes" milta hai, invented jawab nahi.
>
> Built solo for the Great Indian AI Internship Challenge on Gnani AI
> — Prisma v3.0 (STT) + Timbre v3.0 (TTS). Honest note: Evon v3.3 ka
> abhi koi public API endpoint nahi hai, isliye answers ek labelled
> local notes bank se aate hain.
>
> 🔗 Live: <LIVE_URL> | 💻 Repo: https://github.com/MSAbhishek22/bolopadhai
> 🎥 Demo: <YOUTUBE_URL>
>
> #GreatIndianAIInternshipChallenge #GnaniAI
> Tag: Gnani AI (company page)

## 5. Checklist (in order — post BEFORE submitting)

- [ ] Render deploy live + smoke test done (§3–§4 of the runbook),
      credits noted
- [ ] Demo video recorded from the live URL (`demo/record_bolopadhai.py`),
      60–90 s, reviewed (no secrets in frame)
- [ ] Video uploaded to YouTube as PUBLIC on @msabhishek4564,
      watch page verified playing
- [ ] X and/or LinkedIn post PUBLIC with both hashtags + Gnani AI tag,
      video linked, post URL(s) copied
- [ ] Submission form (forms.cloud.microsoft/r/dfFShbp7W7) filled:
      title, problem, users, models (Prisma v3.0 + Timbre v3.0; Evon
      NOT claimed), contribution, video link, write-up (§2),
      nominated post link(s)
- [ ] Confirmation text/ID from the form saved here + in the report
