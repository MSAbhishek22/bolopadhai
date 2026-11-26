// BoloPadhai front-end — stdlib backend, no build step.
// Voice: MediaRecorder -> POST /api/voice (mock STT today, Prisma later).
// Spoken reply: real Timbre audio when available; otherwise the
// browser's built-in voice, ALWAYS labelled as a stand-in.
const $ = (id) => document.getElementById(id);
let lastAnswer = "", lastLang = "hi-IN", mediaRecorder = null, chunks = [];

async function loadStatus() {
  try {
    const r = await fetch("/api/health"); const j = await r.json();
    $("status").textContent =
      `Provider: ${j.provider.provider} (${j.provider.ok ? "ready" : "error"}) · ` +
      `STT ${j.stt_model} · TTS ${j.tts_model} · Evon: ${j.evon}`;
    $("modeLine").textContent = j.provider.provider === "real"
      ? "LIVE mode — Prisma v3.0 sunta hai, Timbre v3.0 bolta hai; jawab local notes bank se hai (har jawab pe labelled)."
      : "MOCK mode — abhi koi Gnani key nahi judi, isliye STT/TTS labelled stand-in hain; jawab local notes bank se hai. Real Gnani sirf config se judta hai — README / API_WIRING.md dekho.";
  } catch (e) {
    $("status").textContent = "Backend not reachable — run: python3 server.py";
    $("modeLine").textContent = "Backend not reachable.";
  }
}
async function loadHistory() {
  try {
    const r = await fetch("/api/history"); const j = await r.json();
    $("history").innerHTML = (j.history || []).slice().reverse().map(h =>
      `<li><b>${h.mix || ""}</b> — ${escapeHtml(h.question || "")}</li>`).join("") || "<li>Abhi koi history nahi.</li>";
  } catch (e) { /* history is optional */ }
}
function escapeHtml(s){return s.replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));}

function showResult(j) {
  $("answerCard").classList.remove("hidden");
  $("question").textContent = j.question || "";
  $("mixBadge").textContent = j.mix || "";
  $("answer").textContent = j.answer || j.error || "";
  lastAnswer = j.answer || ""; lastLang = j.speak_lang || "hi-IN";
  $("source").textContent = j.source
    ? `Source: ${j.source} · Reasoning: ${j.reasoning_model || ""} · Provider: ${j.provider || ""}`
    : "";
  const tts = j.tts || {};
  $("ttsNote").textContent = tts.audio_available
    ? "🔊 Timbre v3.0 audio — Gnani se bola gaya jawab."
    : (tts.mock_note || "🔊 Browser voice stand-in — Timbre key judne ke baad asli Gnani awaaz aayegi.");
  if (tts.audio_b64) playBase64(tts.audio_b64);
  loadHistory();
}
function playBase64(b64) {
  const bin = atob(b64); const bytes = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
  const url = URL.createObjectURL(new Blob([bytes], { type: "audio/wav" }));
  new Audio(url).play().catch(() => {});
}
function speakBrowser() {
  speechSynthesis.cancel();
  if (!lastAnswer) return;
  const u = new SpeechSynthesisUtterance(lastAnswer);
  u.lang = lastLang; speechSynthesis.speak(u);
}
async function ask(q) {
  const r = await fetch("/api/ask", { method: "POST",
    headers: { "Content-Type": "application/json" }, body: JSON.stringify({ question: q }) });
  showResult(await r.json());
}
$("askBtn").onclick = () => { const q = $("q").value.trim(); if (q) ask(q); };
$("q").addEventListener("keydown", e => { if (e.key === "Enter") $("askBtn").click(); });
document.querySelectorAll(".samples button").forEach(b => b.onclick = () => { $("q").value = b.dataset.q; ask(b.dataset.q); });
$("speakBtn").onclick = speakBrowser;
$("stopBtn").onclick = () => speechSynthesis.cancel();

$("recBtn").onclick = async () => {
  if (mediaRecorder && mediaRecorder.state === "recording") { mediaRecorder.stop(); return; }
  try {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    chunks = [];
    // Gnani STT accepts .wav/.mp3/.flac/.ogg/.m4a/.aac — NOT .webm.
    // Prefer mp4 (m4a) when the browser can record it; else webm and the
    // server transcodes with ffmpeg when available.
    let mime = "", recName = "recording.webm", recType = "audio/webm";
    if (window.MediaRecorder && MediaRecorder.isTypeSupported("audio/mp4")) {
      mime = "audio/mp4"; recName = "recording.m4a"; recType = "audio/mp4";
    }
    mediaRecorder = mime ? new MediaRecorder(stream, { mimeType: mime })
                         : new MediaRecorder(stream);
    mediaRecorder._recName = recName; mediaRecorder._recType = recType;
    mediaRecorder.ondataavailable = e => chunks.push(e.data);
    mediaRecorder.onstop = async () => {
      stream.getTracks().forEach(t => t.stop());
      $("recBtn").classList.remove("recording"); $("recBtn").textContent = "🎙️ Bolke Poochho";
      $("recState").textContent = "Bhej rahe hain…";
      const fd = new FormData();
      fd.append("audio", new Blob(chunks, { type: mediaRecorder._recType || "audio/webm" }),
                mediaRecorder._recName || "recording.webm");
      const r = await fetch("/api/voice", { method: "POST", body: fd });
      const j = await r.json();
      if (j.ok) showResult(j);
      else { $("answerCard").classList.remove("hidden"); $("answer").textContent = j.error || "STT failed."; $("ttsNote").textContent = (j.stt && j.stt.mock_note) || ""; $("source").textContent = "STT ne audio transcribe nahi kiya — text box se poochho, ya dobara bolo."; }
      $("recState").textContent = "Tap karo, apna doubt bolo — jaise dost se poochhte ho.";
    };
    mediaRecorder.start();
    $("recBtn").classList.add("recording"); $("recBtn").textContent = "⏺ Recording… tap to stop";
    $("recState").textContent = "Sun rahe hain… boliye!";
  } catch (e) { $("recState").textContent = "Mic nahi mila — browser permission do, ya text box use karo."; }
};
loadStatus(); loadHistory();

// --- Doubt Galaxy: CSS-3D ring of the 6 notes topics --------------------
// Drag to spin (transform only), slow auto-spin, click a topic to ask it.
// Respects prefers-reduced-motion: no auto-spin, drag still works.
(function galaxy() {
  const ring = $("galaxyRing"), box = $("galaxy");
  if (!ring || !box) return;
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  let ry = -18, dragging = false, lastX = 0, moved = 0, spinning = !reduceMotion;
  let userTouched = false; // after first drag/tap, attract-mode spin stops for good
  function render() { ring.style.transform = `translateZ(-40px) rotateY(${ry}deg)`; }
  function tick() { if (spinning && !dragging) { ry += 0.12; render(); } requestAnimationFrame(tick); }
  // NOTE: no setPointerCapture here — capturing retargets the following
  // click to the box, so a tap on a topic would never reach its button.
  // Drag end is also watched on window, so a release outside the box
  // still ends the drag cleanly.
  box.addEventListener("pointerdown", e => { dragging = true; moved = 0; lastX = e.clientX; userTouched = true; spinning = false; });
  box.addEventListener("pointermove", e => {
    if (!dragging) return;
    const dx = e.clientX - lastX; lastX = e.clientX; moved += Math.abs(dx);
    ry += dx * 0.35; render();
  });
  function endDrag() { if (!dragging) return; dragging = false; setTimeout(() => { moved = 0; }, 50); }
  box.addEventListener("pointerup", endDrag);
  box.addEventListener("pointercancel", endDrag);
  window.addEventListener("pointerup", endDrag);
  window.addEventListener("pointercancel", endDrag);
  box.addEventListener("pointerenter", () => { spinning = false; });
  box.addEventListener("pointerleave", () => { spinning = !reduceMotion && !userTouched; });
  ring.addEventListener("focusin", () => { spinning = false; });
  ring.addEventListener("focusout", () => { spinning = !reduceMotion && !userTouched; });
  ring.querySelectorAll(".topic").forEach(b => b.addEventListener("click", () => {
    if (moved > 6) return; // it was a drag, not a tap
    $("q").value = b.dataset.q; ask(b.dataset.q);
  }));
  render(); requestAnimationFrame(tick);
})();
