# BoloPadhai — Design Constitution

**Date:** 12 Nov 2026 · **Project:** Great Indian AI Internship Challenge (Gnani AI)
**Style pick (1 of 10):** Dark "night-study desk" — a single-column,
voice-first study companion. Not glassmorphism, not a dashboard grid.

## Personality and tone
A patient friend on a night study call, not a tutor on a stage. Warm,
plain Hinglish; short answers; honest about limits ("mere notes mein
nahi hai" instead of a confident invention). The UI should feel like
talking, not like filling a form.

## Target user and context
Tier-2/3 BTech students (like the builder, Shobhit University, Meerut)
studying late on a phone, often on patchy data, asking doubts the way
they'd ask a friend — Roman Hindi + English mixed in one sentence.
One thumb, one mic button, no account, no setup.

## Visual metaphor — the night desk
A dark desk at night: slate background, one warm amber lamp (the mic
button), green "go" action. The Doubt Galaxy is the desk's orrery —
the six notes topics orbiting where the student can spin them.

## Palette (semantic roles)
| Role | Value | Use |
|---|---|---|
| Night desk | `#0f172a` | Page background |
| Desk card | `#1e293b` | Cards |
| Card edge | `#334155` | Borders |
| Lamp amber | `#f59e0b` | Mic button, mix badge, topic chips |
| Lamp text | `#111827` | Text on amber |
| Go green | `#22c55e` | Ask button |
| Muted | `#94a3b8` | Secondary text, source labels |
| Body text | `#f1f5f9` | Primary text |
| Recording red | `#ef4444` | Mic while recording |

## Typography
System stack only (`system-ui, -apple-system, "Segoe UI", Roboto`) —
no webfont download on slow connections. Hierarchy: 2rem bold title,
1.05rem amber tagline, 1rem body, 0.82–0.85rem muted labels. Answers
use `line-height: 1.65` + `white-space: pre-wrap` for readability.

## Layout and composition
Single column, `max-width: 720px`, centred. Order: header (title +
tagline + provider status) → ask card (mic + text box + samples) →
Doubt Galaxy → answer card → history → footer (honest mode line).
No sidebar, no nav — one job per screen.

## Component behaviour
- Mic button: amber pill; while recording turns red + pulses (opacity
  only). Tap again to stop. Mic failure shows a plain-language message,
  never a dead button.
- Ask: green button; Enter in the text box also asks. Empty question
  is rejected by the server with a Hinglish error.
- Sample chips + galaxy topics: one tap fills the box and asks.
- Answer card: hidden until the first answer; shows question, mix
  badge (hinglish/hindi/english), answer, source line, speak/stop
  buttons, TTS note (real Timbre audio vs browser-voice stand-in).
- History: last 20 turns, newest last in storage, shown reversed.

## Motion language
Transform + opacity only. Mic pulse (opacity), galaxy auto-spin
(rotateY, slow, stops on first touch/hover/focus), topic hover colour
change. No particles, no parallax, no entrance choreography — the
voice loop is the experience, motion must never delay it.

## 3D concept — the Doubt Galaxy
A CSS-3D ring (`perspective: 800px`, `preserve-3d`) holding the six
notes topics. Why it exists: it shows the honest boundary of the
local notes bank — what the app can answer — as a space the user can
spin and tap, instead of a hidden list. Drag rotates (rotateY);
tap a front topic to ask it. Far-side chips hide (`backface-visibility:
hidden`), like a real orrery. Fallback: if 3D transforms are
unsupported the chips still render as a wrapped row of buttons (they
are plain `<button>`s in the DOM). Reduced motion: no auto-spin.

## Responsive behaviour
Desktop 1280px: centred 720px column. Mobile 390px: same column,
padded 16px; mic row wraps; ask row keeps input + button on one line
(input shrinks); galaxy clips at the edges (overflow hidden) and
still spins by touch. Verified: no horizontal overflow at 390px.

## Accessibility and reduced motion
- All controls are real `<button>`s / labelled input; focus-visible
  styles on topics; galaxy has `role="list"` + `aria-label`.
- `prefers-reduced-motion: reduce` disables mic pulse and galaxy
  auto-spin; drag still works.
- Colour contrast: amber-on-dark and white-on-slate pass for large
  text and UI labels; muted `#94a3b8` is used only for secondary text.

## References (inspected 12 Nov 2026)
- Verity (own project, geek-room): light paper desk + evidence
  constellation — learned the 3D-as-content idea; did NOT copy the
  light palette or the blue receipt language.
- Gnani console / docs.gnani.ai: voice-first product language —
  learned to label the provider + models on screen; did NOT copy
  their marketing layout.
- Duolingo voice exercises (category reference): one big mic action
  + short spoken turns — learned the single-action hierarchy.
- Google's "Immersive Reader" (typography reference): short lines,
  generous line-height for reading aloud — learned the answer
  typography (1.65 line-height).
- Spline 3D carousels (3D reference): draggable rings — learned the
  drag-to-spin ring; built it in pure CSS instead of WebGL to keep
  the page light on low-end phones.
