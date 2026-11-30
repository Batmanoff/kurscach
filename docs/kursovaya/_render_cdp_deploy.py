# -*- coding: utf-8 -*-
"""Attach to Edge CDP :9222 and create Render Web Service for kurscach."""
from __future__ import annotations

import json
import os
import re
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

OUT = Path(r"C:\Users\batma\Desktop\Swaga-kursovaya-screens")
OUT.mkdir(parents=True, exist_ok=True)
LOG = OUT / "render-cdp-log.txt"
EMAIL = "batmanoff98@gmail.com"


def log(msg: str):
    line = f"{time.strftime('%H:%M:%S')} {msg}"
    print(line, flush=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(line + "\n")


def shot(page, name: str):
    p = OUT / name
    page.screenshot(path=str(p), full_page=True)
    log(f"shot {p.name}")


def try_login(page) -> bool:
    url = page.url
    log(f"url={url}")
    if "dashboard.render.com" in url and "login" not in url and "accounts.google" not in url:
        return True

    pwd = os.environ.get("RENDER_PASSWORD", "").strip()

    # Google account chooser / email
    if "accounts.google.com" in url or page.locator('input[type="email"]').count():
        email_box = page.locator('input[type="email"], #identifierId').first
        if email_box.count():
            email_box.fill(EMAIL)
            page.get_by_role("button", name=re.compile("Далее|Next", re.I)).click()
            time.sleep(3)
            shot(page, "render-g-after-email.png")
        if page.locator('input[type="password"]').count():
            if not pwd:
                log("NEED_PASSWORD: Google password field shown; RENDER_PASSWORD unset")
                return False
            page.locator('input[type="password"]').first.fill(pwd)
            page.get_by_role("button", name=re.compile("Далее|Next", re.I)).click()
            time.sleep(5)
            shot(page, "render-g-after-password.png")

    # Render native login
    if "login" in page.url and page.locator('input[type="email"], input[name="email"]').count():
        page.locator('input[type="email"], input[name="email"]').first.fill(EMAIL)
        if page.locator('input[type="password"]').count():
            if not pwd:
                log("NEED_PASSWORD: Render password field; RENDER_PASSWORD unset")
                return False
            page.locator('input[type="password"]').first.fill(pwd)
        for sel in ('button[type="submit"]', 'button:has-text("Sign in")', 'button:has-text("Log in")'):
            if page.locator(sel).count():
                page.locator(sel).first.click()
                break
        time.sleep(5)

    # Google button on Render login
    if "login" in page.url:
        for sel in ('button:has-text("Google")', 'a:has-text("Google")', 'text=Continue with Google'):
            if page.locator(sel).count():
                page.locator(sel).first.click()
                time.sleep(4)
                return try_login(page)

    page.goto("https://dashboard.render.com/", wait_until="domcontentloaded")
    time.sleep(3)
    return "login" not in page.url and "accounts.google" not in page.url


def configure_and_create(page) -> str | None:
    page.goto("https://dashboard.render.com/web/new", wait_until="domcontentloaded")
    time.sleep(4)
    shot(page, "render-web-new.png")

    # Search repo
    for sel in ('input[placeholder*="Search"]', 'input[type="search"]', 'input[placeholder*="Filter"]'):
        if page.locator(sel).count():
            page.locator(sel).first.fill("kurscach")
            time.sleep(2)
            break
    for text in ("Batmanoff/kurscach", "kurscach"):
        loc = page.get_by_text(text, exact=False)
        if loc.count():
            loc.first.click()
            log(f"selected {text}")
            time.sleep(3)
            break
    shot(page, "render-repo-selected.png")

    # Fill fields (UI varies)
    def fill_any(selectors, value, label):
        for sel in selectors:
            loc = page.locator(sel)
            if loc.count():
                try:
                    loc.first.fill(value)
                    log(f"filled {label}")
                    return True
                except Exception:
                    pass
        return False

    fill_any(['input[name="name"]', '#name', 'input[placeholder="Name"]'], "swaga", "name")
    fill_any(
        [
            'input[name="rootDir"]',
            'input[name="rootDirectory"]',
            'input[placeholder*="Root Directory"]',
            'input[aria-label*="Root"]',
        ],
        "fashion-store/backend",
        "rootDir",
    )
    fill_any(
        ['input[name="buildCommand"]', 'textarea[name="buildCommand"]', 'input[placeholder*="Build"]'],
        "pip install -r requirements.txt && python seed.py",
        "build",
    )
    fill_any(
        ['input[name="startCommand"]', 'textarea[name="startCommand"]', 'input[placeholder*="Start"]'],
        "gunicorn -b 0.0.0.0:$PORT -w 2 run:app",
        "start",
    )

    # Advanced / env sometimes needed — try Instance Type Free
    free = page.get_by_text(re.compile(r"Free", re.I))
    if free.count():
        try:
            free.first.click()
            log("picked Free")
        except Exception:
            pass

    shot(page, "render-filled.png")

    for label in ("Create Web Service", "Deploy Web Service", "Create Service", "Create", "Deploy"):
        btn = page.get_by_role("button", name=re.compile(label, re.I))
        if btn.count():
            try:
                btn.first.click()
                log(f"clicked {label}")
                time.sleep(6)
                break
            except Exception as e:
                log(f"{label}: {e}")
    shot(page, "render-created.png")

    public = None
    for i in range(36):  # ~6 min
        body = ""
        try:
            body = page.inner_text("body")
        except Exception:
            pass
        html = page.content()
        urls = re.findall(r"https://[a-z0-9.-]+\.onrender\.com", (html + "\n" + body), flags=re.I)
        urls = [u.rstrip("/") for u in dict.fromkeys(urls)]
        if urls:
            public = urls[0]
            log(f"url candidate {public}")
        low = body.lower()
        if public and ("live" in low or "deploy succeeded" in low or "your service is live" in low):
            log("live detected")
            break
        if i % 3 == 0:
            shot(page, f"render-wait-{i:02d}.png")
        time.sleep(10)
    return public


def main() -> int:
    LOG.write_text("", encoding="utf-8")
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp("http://127.0.0.1:9222")
        context = browser.contexts[0]
        page = context.pages[0] if context.pages else context.new_page()
        page.set_default_timeout(90000)
        page.goto("https://dashboard.render.com/", wait_until="domcontentloaded")
        time.sleep(3)
        shot(page, "render-cdp-start.png")
        if not try_login(page):
            (OUT / "render-public-url.txt").write_text("", encoding="utf-8")
            return 2
        shot(page, "render-logged-in.png")
        public = configure_and_create(page)
        (OUT / "render-public-url.txt").write_text(public or "", encoding="utf-8")
        (OUT / "render-deploy-meta.json").write_text(
            json.dumps({"public_url": public, "page_url": page.url}, indent=2), encoding="utf-8"
        )
        log(f"DONE {public}")
        return 0 if public else 3


if __name__ == "__main__":
    sys.exit(main())
