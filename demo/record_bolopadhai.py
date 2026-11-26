"""Record BoloPadhai demo video from the LIVE URL with Playwright
video capture. Real actions on the live link:
  1. open live URL, wait for Provider: real
  2. tap mic, speak a real Hinglish doubt (fake mic capture from a
     Timbre-generated question wav), Prisma transcribes it for real
  3. answer appears + Timbre audio note; tap Jawab Suno
  4. type a second doubt; History fills
  5. drag the Doubt Galaxy, tap a topic
  6. close on the honest footer
Silent video (Playwright captures video only), 1280x720, target 60-90s.

Question audio: --question-wav <file.wav> — a real recording of the
spoken question ("Thermodynamics ka second law samjhao, example ke
saath"), e.g. generated in the Gnani console playground (Timbre) and
saved as 16-bit PCM wav. If not given, the mic segment is skipped and
the demo uses typed questions only — the log says so plainly.
Run AFTER the Render deploy + live smoke test.
Usage: python3 demo/record_bolopadhai.py <live-url> [--question-wav demo/question.wav]
"""
import os
import subprocess
import sys
import time

from playwright.sync_api import sync_playwright

URL = sys.argv[1] if len(sys.argv) > 1 else "https://bolopadhai.onrender.com"
QUESTION_WAV = None
if "--question-wav" in sys.argv:
    QUESTION_WAV = sys.argv[sys.argv.index("--question-wav") + 1]
DEMO_DIR = os.path.dirname(os.path.abspath(__file__))
QUESTION = "Thermodynamics ka second law samjhao, example ke saath"


def sleep(s):
    time.sleep(s)


def audio_duration(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "format=duration", "-of", "csv=p=0", path],
                       capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return 5.0


with sync_playwright() as p:
    args = ["--no-sandbox", "--ignore-certificate-errors"]
    if QUESTION_WAV:
        args += ["--use-fake-device-for-media-stream",
                 f"--use-file-for-fake-audio-capture={os.path.abspath(QUESTION_WAV)}"]
    browser = p.chromium.launch(
        headless=True,
        executable_path="/home/hatch/.cache/ms-playwright/chromium-1248/chrome-linux64/chrome",
        args=args,
        proxy={"server": "http://127.0.0.1:18080"})
    ctx = browser.new_context(
        viewport={"width": 1280, "height": 720},
        record_video_dir=DEMO_DIR,
        record_video_size={"width": 1280, "height": 720},
        permissions=["microphone"] if QUESTION_WAV else [],
    )
    page = ctx.new_page()
    # Render free tier cold-starts (~30-60s); wait generously.
    page.goto(URL, wait_until="domcontentloaded", timeout=120000)
    deadline = time.time() + 150
    status = ""
    while time.time() < deadline:
        try:
            status = page.inner_text("#status")
            if "real" in status and "ready" in status:
                break
        except Exception:
            pass
        sleep(3)
    print("STATUS:", status.replace("\n", " | "), flush=True)
    assert "real" in status, "live app is not in real provider mode"
    sleep(2)
    if QUESTION_WAV:
        # 1. Voice: tap mic, let the fake capture play, tap to stop.
        dur = audio_duration(QUESTION_WAV)
        print("question audio duration:", dur, "s", flush=True)
        page.click("#recBtn")
        sleep(dur + 2.5)
        page.click("#recBtn")
        # wait for the answer card with a real transcript
        page.wait_for_selector("#answerCard:not(.hidden)", timeout=60000)
        sleep(2)
        q = page.inner_text("#question")
        print("TRANSCRIPT:", q, flush=True)
        assert q.strip(), "empty transcript — Prisma did not hear the question"
        print("TTS NOTE:", page.inner_text("#ttsNote"), flush=True)
        sleep(2)
        # hear the spoken answer (audio plays; video is silent, UI shows it)
        try:
            page.click("#speakBtn")
            sleep(3)
        except Exception as e:
            print("speak click skipped:", repr(e)[:100], flush=True)
    else:
        print("NO question wav — mic segment skipped (typed questions only)",
              flush=True)
    # 2. Typed second doubt.
    page.fill("#q", "DBMS mein normalization kya hota hai?")
    page.click("#askBtn")
    page.wait_for_timeout(4000)
    print("TYPED Q:", page.inner_text("#question"), flush=True)
    sleep(2)
    # 3. History + galaxy.
    page.locator("#history").scroll_into_view_if_needed(); sleep(2)
    page.locator("#galaxy").scroll_into_view_if_needed(); sleep(1)
    box = page.locator("#galaxy").bounding_box()
    cx, cy = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
    page.mouse.move(cx, cy)
    page.mouse.down()
    for dx in range(0, 220, 20):
        page.mouse.move(cx + dx, cy, steps=2)
        sleep(0.05)
    page.mouse.up()
    sleep(2)
    front = page.evaluate("""() => {
      let best = null, bestW = 0;
      document.querySelectorAll('.topic').forEach(b => {
        const w = b.getBoundingClientRect().width;
        if (w > bestW) { bestW = w; best = b; }
      });
      const r = best.getBoundingClientRect();
      return {x: r.x + r.width / 2, y: r.y + r.height / 2, q: best.dataset.q};
    }""")
    page.mouse.click(front["x"], front["y"])
    page.wait_for_timeout(4000)
    print("GALAXY Q:", page.inner_text("#question"), flush=True)
    sleep(2)
    # 4. Closing shot: footer (honest labels) + status.
    page.locator("footer").scroll_into_view_if_needed(); sleep(3)
    video_path = page.video.path()
    ctx.close()
    browser.close()
    print("VIDEO SAVED:", video_path, flush=True)
    mp4 = os.path.join(DEMO_DIR, "bolopadhai-demo-final.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", video_path,
                    "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-movflags", "+faststart", mp4], check=True)
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "format=duration,size", "-of", "csv=p=0", mp4],
                       capture_output=True, text=True)
    print("MP4:", mp4, "| duration,size:", r.stdout.strip(), flush=True)
