![BoloPadhai](https://capsule-render.vercel.app/api?type=waving&color=0:0d1117,50:1f6feb,100:8957e5&height=180&section=header&text=BoloPadhai&fontSize=42&fontColor=ffffff&animation=fadeIn)

# 🗣️ BoloPadhai — Speak, Study, Learn

> **A voice-first Hindi learning companion: if you can speak, you can study — no typing, no English required.**

![Chapter](https://img.shields.io/badge/Chapter-2026%20·%20Voice--First%20Era-blueviolet?style=for-the-badge)
![Built](https://img.shields.io/badge/Built-Nov%202026-1f6feb?style=for-the-badge)
![Status](https://img.shields.io/badge/GitHub%20repo-Code%20in%20this%20repo-green?style=for-the-badge)

---

## 📖 The Story

"Bolo" means *speak*. "Padhai" means *study*. Put together, they're a promise aimed at the learner India forgets: the one who is sharp, curious and hardworking — but locked out of apps that demand fluent English and confident typing before they'll teach anything.

BoloPadhai was built in November 2026 as a voice-first Hindi learning app: you ask out loud, in your own language, and the lesson comes back as speech. It was built for Gnani AI's Great Indian AI Internship Challenge — which closed earlier than announced (10 Nov 2026), before this build's submission window arrived. The challenge ended; the idea didn't.

> ⚠️ **Honest status:** the full build now lives in this repository, and the landing page is served from it at https://msabhishek22.github.io/bolopadhai/ — the app itself runs as a Python server (`server.py`), so the Pages site is the static front end only. Local test suite: **27/27 passing**. Live speech-to-text / text-to-speech verification was **not** completed, and no live demo link is claimed.

---

## 🎯 The Problem

- ⌨️ Most learning apps assume you can *type* your doubt — in English — before you can learn anything.
- 🎓 Hindi-medium students hit a language wall around content that was never a knowledge wall.
- 🗣️ Speaking is the most natural interface humans have; education software uses it the least.

## 👥 Who It's For

- 🇮🇳 **Hindi-first learners** — school and college students who think in Hindi and study in translation.
- 📱 **First-generation smartphone learners** — comfortable speaking to their phone, not typing essays into it.
- 👩‍🏫 **Teachers in Hindi-medium classrooms** — a speak-and-listen practice companion for their students.

## ✨ What It Does

> Features below describe the local build (November 2026), not anything downloadable from this repo yet:

- 🎙️ **Ask by speaking** — doubts go in as Hindi voice, not typed text.
- 🔊 **Learn by listening** — answers come back as spoken Hindi, closing the loop for low-literacy and eyes-busy learners.
- 🧩 **Speech-API architecture** — built around hosted speech-to-text / text-to-speech APIs (with a hard lesson baked in: when one provider turned out to have no usable REST endpoint, the build was re-routed to speech APIs that actually answer).

## 🔑 USP

**Voice is not a feature here — it's the whole interface.** No keyboard-first design with a mic button bolted on. For a learner who can speak Hindi but struggles to type English, BoloPadhai removes the entrance exam that every other app silently sets.

## 🛠️ Tech Stack

- 🗣️ Hosted **speech-to-text & text-to-speech APIs** (Gemini-family speech stack, re-routed during the build when the first-choice provider proved to have no REST endpoint)
- 💻 Local-first build & test setup — **27/27 local tests passing**; live STT/TTS run still unverified, stated plainly.

## 🚀 Future Plans

- [ ] Push the local codebase to this repo — an empty repo for a finished build helps no one.
- [ ] Complete a verified live voice round-trip (speak → answer → spoken reply) and record it.
- [ ] Carry the voice engine into the *India Runs on Voice* track, where the same speak-first idea fits naturally.
- [ ] Add more Indian languages beyond Hindi.

## 🔗 More From The Builder

**Built by [M S Abhishek](https://github.com/MSAbhishek22)** — voice, vernacular and Bharat-first interfaces are a recurring thread across the portfolio (see NoteVault Bharat and Inventa).
👉 **[github.com/MSAbhishek22](https://github.com/MSAbhishek22)**

> *"Education belongs to everyone — language should never be its wall."*
