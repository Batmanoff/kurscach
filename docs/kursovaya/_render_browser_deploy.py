# -*- coding: utf-8 -*-
"""Create Render Web Service via Edge (reuse logged-in Google/Render session)."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

OUT = Path(r"C:\Users\batma\Desktop\Swaga-kursovaya-screens")
OUT.mkdir(parents=True, exist_ok=True)
LOG = OUT / "render-deploy-log.txt"
EDGE = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
if not EDGE.exists():
    EDGE = Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe")
PROFILE_SRC = Path(os_path := r"C:\Users\batma\AppData\Local\Microsoft\Edge\User Data")
PROFILE_COPY = Path(r"C:\Users\batma\AppData\Local\Temp\edge-render-swaga")
CDP = 9229


def log(msg: str):
    line = f"{time.strftime('%H:%M:%S')} {msg}"
    print(line, flush=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(line + "\n")


def copy_profile():
    if PROFILE_COPY.exists():
        shutil.rmtree(PROFILE_COPY, ignore_errors=True)
    PROFILE_COPY.mkdir(parents=True, exist_ok=True)
    # Minimal copy for cookies/login: Default + Local State
    for name in ("Local State", "First Run"):
        src = PROFILE_SRC / name
        if src.exists():
            shutil.copy2(src, PROFILE_COPY / name)
    default_src = PROFILE_SRC / "Default"
    default_dst = PROFILE_COPY / "Default"
    default_dst.mkdir(exist_ok=True)
    # Copy key session files (skip locks / cache)
    keep = {
        "Cookies",
        "Cookies-journal",
        "Login Data",
        "Login Data For Account",
        "Preferences",
        "Secure Preferences",
        "Web Data",
        "Network",
    }
    for item in default_src.iterdir():
        if item.name in keep or item.name.startswith("Login"):
            try:
                if item.is_dir():
                    shutil.copytree(item, default_dst / item.name, dirs_exist_ok=True)
                else:
                    shutil.copy2(item, default_dst / item.name)
            except Exception as e:
                log(f"skip {item.name}: {e}")
    # Network cookies often live under Default/Network
    net = default_src / "Network"
    if net.exists():
        try:
            shutil.copytree(net, default_dst / "Network", dirs_exist_ok=True)
        except Exception as e:
            log(f"network copy: {e}")


def launch_edge():
    copy_profile()
    # Close nothing — use copied profile
    args = [
        str(EDGE),
        f"--remote-debugging-port={CDP}",
        f"--user-data-dir={PROFILE_COPY}",
        "--no-first-run",
        "--no-default-browser-check",
        "https://dashboard.render.com/",
    ]
    log("launching Edge CDP")
    return subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def save_shot(page, name: str):
    path = OUT / name
    page.screenshot(path=str(path), full_page=True)
    log(f"shot {path}")


def main() -> int:
    LOG.write_text("", encoding="utf-8")
    proc = launch_edge()
    time.sleep(4)
    public_url = None
    try:
        with sync_playwright() as p:
            browser = p.chromium.connect_over_cdp(f"http://127.0.0.1:{CDP}")
            context = browser.contexts[0] if browser.contexts else browser.new_context()
            page = context.pages[0] if context.pages else context.new_page()
            page.set_default_timeout(60000)
            page.goto("https://dashboard.render.com/", wait_until="domcontentloaded")
            time.sleep(3)
            save_shot(page, "render-01-dashboard.png")
            url = page.url
            log(f"url={url}")
            content = page.content().lower()

            if "login" in url or "signin" in url or "sign in" in content[:2000]:
                log("not logged in — trying Google button if present")
                for sel in (
                    'button:has-text("Google")',
                    'a:has-text("Google")',
                    'button:has-text("Continue with Google")',
                    'text=Continue with Google',
                ):
                    loc = page.locator(sel).first
                    if loc.count():
                        loc.click()
                        time.sleep(5)
                        break
                save_shot(page, "render-02-login.png")
                # Email/password fallback from env (never print)
                email = "batmanoff98@gmail.com"
                pwd = __import__("os").environ.get("RENDER_PASSWORD", "").strip()
                if pwd and ("login" in page.url or page.locator('input[type="email"], input[name="email"]').count()):
                    log("filling email/password form (secret present)")
                    if page.locator('input[type="email"], input[name="email"]').count():
                        page.fill('input[type="email"], input[name="email"]', email)
                    if page.locator('input[type="password"]').count():
                        page.fill('input[type="password"]', pwd)
                    for sel in ('button[type="submit"]', 'button:has-text("Sign in")', 'button:has-text("Log in")'):
                        if page.locator(sel).count():
                            page.locator(sel).first.click()
                            break
                    time.sleep(5)
                    save_shot(page, "render-03-after-login.png")

            page.goto("https://dashboard.render.com/", wait_until="domcontentloaded")
            time.sleep(3)
            save_shot(page, "render-04-home.png")
            if "login" in page.url:
                log("BLOCKED: still on login — need Google session or RENDER_PASSWORD in env")
                (OUT / "render-public-url.txt").write_text("", encoding="utf-8")
                return 2

            # Prefer Blueprint from render.yaml
            page.goto("https://dashboard.render.com/blueprint/new", wait_until="domcontentloaded")
            time.sleep(3)
            save_shot(page, "render-05-blueprint.png")

            # Or New Web Service
            page.goto("https://dashboard.render.com/web/new", wait_until="domcontentloaded")
            time.sleep(4)
            save_shot(page, "render-06-web-new.png")

            # Select repo Batmanoff/kurscach if listed
            repo_clicked = False
            for text in ("kurscach", "Batmanoff/kurscach", "king-of-abyss"):
                loc = page.get_by_text(text, exact=False)
                if loc.count():
                    try:
                        loc.first.click(timeout=3000)
                        repo_clicked = True
                        log(f"clicked repo text={text}")
                        break
                    except Exception as e:
                        log(f"repo click fail {text}: {e}")
            time.sleep(2)
            save_shot(page, "render-07-repo.png")

            # Connect GitHub / search
            search = page.locator('input[placeholder*="Search"], input[type="search"]')
            if search.count():
                search.first.fill("kurscach")
                time.sleep(2)
                loc = page.get_by_text("kurscach", exact=False)
                if loc.count():
                    loc.first.click()
                    repo_clicked = True
                    log("selected kurscach via search")
            save_shot(page, "render-08-after-search.png")

            # Fill configuration fields if on configure page
            time.sleep(2)
            # Name
            for sel in ('input[name="name"]', 'input[placeholder*="Name"]', "#name"):
                if page.locator(sel).count():
                    page.fill(sel, "swaga")
                    break
            # Root directory
            for sel in (
                'input[name="rootDir"]',
                'input[name="rootDirectory"]',
                'input[placeholder*="Root"]',
                'input[aria-label*="Root"]',
            ):
                if page.locator(sel).count():
                    page.fill(sel, "fashion-store/backend")
                    log("set rootDir")
                    break
            # Build command
            for sel in ('input[name="buildCommand"]', 'textarea[name="buildCommand"]', 'input[placeholder*="Build"]'):
                if page.locator(sel).count():
                    page.fill(sel, "pip install -r requirements.txt && python seed.py")
                    break
            # Start command
            for sel in ('input[name="startCommand"]', 'textarea[name="startCommand"]', 'input[placeholder*="Start"]'):
                if page.locator(sel).count():
                    page.fill(sel, "gunicorn -b 0.0.0.0:$PORT -w 2 run:app")
                    break

            save_shot(page, "render-09-configured.png")

            # Create / Deploy button
            for label in ("Create Web Service", "Deploy", "Create Service", "Apply", "Create"):
                btn = page.get_by_role("button", name=re.compile(label, re.I))
                if btn.count():
                    try:
                        btn.first.click()
                        log(f"clicked {label}")
                        time.sleep(5)
                        break
                    except Exception as e:
                        log(f"button {label}: {e}")

            save_shot(page, "render-10-after-create.png")
            time.sleep(3)

            # Extract onrender.com URL from page
            html = page.content()
            urls = re.findall(r"https://[a-zA-Z0-9.-]+\.onrender\.com", html)
            # also from visible text
            body = page.inner_text("body")
            urls += re.findall(r"https://[a-zA-Z0-9.-]+\.onrender\.com", body)
            urls = list(dict.fromkeys(urls))
            log(f"found urls={urls}")
            if urls:
                public_url = urls[0]
            # Wait for deploy if on service page
            for _ in range(24):
                time.sleep(10)
                html = page.content()
                urls = re.findall(r"https://[a-zA-Z0-9.-]+\.onrender\.com", html + page.inner_text("body"))
                urls = list(dict.fromkeys(urls))
                if urls:
                    public_url = urls[0]
                if "live" in page.inner_text("body").lower() or "deploy succeeded" in page.inner_text("body").lower():
                    log("deploy looks live")
                    break
                log("waiting deploy...")
            save_shot(page, "render-11-final.png")

            (OUT / "render-public-url.txt").write_text(public_url or "", encoding="utf-8")
            meta = {"public_url": public_url, "page_url": page.url, "repo_clicked": repo_clicked}
            (OUT / "render-deploy-meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
            log(f"DONE public_url={public_url}")
            return 0 if public_url else 3
    except Exception as e:
        log(f"ERROR {e}")
        (OUT / "render-public-url.txt").write_text("", encoding="utf-8")
        return 1
    finally:
        try:
            proc.terminate()
        except Exception:
            pass


if __name__ == "__main__":
    sys.exit(main())
