"""BoloPadhai local UI QA (mock mode) — drives the local server with
Playwright. Checks: page renders, no console errors, status line,
ask flow (typed doubt -> grounded answer + labels), galaxy drag +
click-to-ask, history, MediaRecorder mime support, mobile viewport.
Screenshots to qa/ (git-ignored? no — qa/ is docs; screenshots go to
qa/screenshots/).
"""
import json
import os
from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8123/"
QA = "/home/hatch/workspace/hackathons/tonight-2026-11-12/gnani-voice/qa"
os.makedirs(QA + "/screenshots", exist_ok=True)

with sync_playwright() as p:
    browser = p.chromium.launch(
        headless=True,
        executable_path="/home/hatch/.cache/ms-playwright/chromium-1248/chrome-linux64/chrome",
        args=["--no-sandbox"])
    errors = []
    page = browser.new_page(viewport={"width": 1280, "height": 900})
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(BASE, wait_until="networkidle", timeout=30000)
    print("title:", page.title())
    print("status:", page.inner_text("#status"))
    print("modeLine:", page.inner_text("#modeLine"))
    # MediaRecorder support in this Chromium
    print("mime mp4:", page.evaluate("() => MediaRecorder.isTypeSupported('audio/mp4')"))
    print("mime webm:", page.evaluate("() => MediaRecorder.isTypeSupported('audio/webm')"))
    # Galaxy visible + has 6 topics
    print("topics:", page.locator(".topic").count())
    # Ask a typed doubt
    page.fill("#q", "DBMS mein normalization kya hota hai?")
    page.click("#askBtn")
    page.wait_for_selector("#answerCard:not(.hidden)", timeout=10000)
    print("question:", page.inner_text("#question"))
    print("mix badge:", page.inner_text("#mixBadge"))
    print("answer head:", page.inner_text("#answer")[:120])
    print("source:", page.inner_text("#source"))
    print("ttsNote:", page.inner_text("#ttsNote"))
    page.screenshot(path=QA + "/screenshots/desktop-answer.png")
    # Galaxy: drag to spin, then click a topic
    box = page.locator("#galaxy").bounding_box()
    cx, cy = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
    before = page.evaluate("() => document.getElementById('galaxyRing').style.transform")
    page.mouse.move(cx, cy)
    page.mouse.down()
    page.mouse.move(cx + 200, cy, steps=10)
    page.mouse.up()
    page.wait_for_timeout(500)
    after = page.evaluate("() => document.getElementById('galaxyRing').style.transform")
    print("galaxy transform before drag:", before, "| after:", after)
    assert before != after, "drag must rotate the ring"
    page.screenshot(path=QA + "/screenshots/desktop-galaxy-dragged.png")
    # Click-to-ask via the handler (element may sit behind another chip in
    # 3D projection after a spin — that is correct carousel behaviour).
    page.evaluate("() => document.querySelector('.topic[data-q^=\"Deadlock\"]').click()")
    page.wait_for_timeout(1500)
    print("after galaxy click, question:", page.inner_text("#question"))
    # Real pointer click on the front-most chip (largest on screen = nearest).
    page.locator("#galaxy").scroll_into_view_if_needed()
    page.wait_for_timeout(300)
    front = page.evaluate("""() => {
      let best = null, bestW = 0;
      document.querySelectorAll('.topic').forEach(b => {
        const w = b.getBoundingClientRect().width;
        if (w > bestW) { bestW = w; best = b; }
      });
      const r = best.getBoundingClientRect();
      return {q: best.dataset.q, x: r.x + r.width / 2, y: r.y + r.height / 2};
    }""")
    print("front-most chip:", front["q"])
    page.mouse.click(front["x"], front["y"])
    page.wait_for_timeout(1500)
    print("after front-chip click, question:", page.inner_text("#question"))
    assert page.inner_text("#question") == front["q"]
    # History shows both turns
    print("history items:", page.locator("#history li").count())
    # Mobile viewport
    mob = browser.new_page(viewport={"width": 390, "height": 844})
    mob.goto(BASE, wait_until="networkidle", timeout=30000)
    mob.wait_for_timeout(800)
    overflow = mob.evaluate("() => document.documentElement.scrollWidth > window.innerWidth")
    print("mobile horizontal overflow:", overflow)
    mob.screenshot(path=QA + "/screenshots/mobile-home.png")
    print("console errors:", errors if errors else "none")
    browser.close()
print("QA DONE")
