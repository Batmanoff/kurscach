# -*- coding: utf-8 -*-
from __future__ import annotations

import json
import re
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

OUT = Path(r"C:\Users\batma\Desktop\Swaga-kursovaya-screens")
OUT.mkdir(parents=True, exist_ok=True)
LOG = OUT / "render-fill-log.txt"


def log(msg: str) -> None:
    line = f"{time.strftime('%H:%M:%S')} {msg}"
    print(line, flush=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(line + "\n")


def shot(page, name: str) -> None:
    page.screenshot(path=str(OUT / name), full_page=True)
    log(f"shot {name}")


def kill_cookies(page) -> None:
    page.evaluate(
        """() => {
      document.querySelectorAll('.osano-cm-window').forEach(e => e.remove());
    }"""
    )


def fill_by_label(page, substr: str, value: str) -> bool:
    ok = page.evaluate(
        """({substr, value}) => {
      const want = substr.toLowerCase();
      for (const inp of document.querySelectorAll('input, textarea')) {
        const lab = (
          (inp.labels && inp.labels[0] ? inp.labels[0].innerText : '') + ' ' +
          (inp.getAttribute('aria-label') || '') + ' ' +
          (inp.placeholder || '') + ' ' +
          (inp.name || '') + ' ' +
          (inp.id || '')
        ).toLowerCase();
        if (lab.includes(want)) {
          const setter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value')
            || Object.getOwnPropertyDescriptor(window.HTMLTextAreaElement.prototype, 'value');
          inp.focus();
          if (setter && setter.set) setter.set.call(inp, value);
          else inp.value = value;
          inp.dispatchEvent(new Event('input', {bubbles: true}));
          inp.dispatchEvent(new Event('change', {bubbles: true}));
          return lab.slice(0, 100);
        }
      }
      return null;
    }""",
        {"substr": substr, "value": value},
    )
    log(f"fill {substr!r} -> {ok}")
    return bool(ok)


def main() -> int:
    LOG.write_text("", encoding="utf-8")
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp("http://127.0.0.1:9222")
        page = browser.contexts[0].pages[0]
        page.set_default_timeout(90000)
        kill_cookies(page)

        # Ensure we're on configure form
        if "kurscach" not in page.inner_text("body").lower():
            page.goto("https://dashboard.render.com/web/new", wait_until="domcontentloaded")
            time.sleep(2)
            kill_cookies(page)
            page.get_by_text("Public Git Repository", exact=False).first.click()
            time.sleep(1)
            page.locator("input").first.fill("https://github.com/Batmanoff/kurscach.git")
            page.get_by_role("button", name=re.compile("Connect", re.I)).first.click()
            time.sleep(3)
            kill_cookies(page)

        shot(page, "render-before-fill.png")

        fill_by_label(page, "unique name", "swaga")
        fill_by_label(page, "name", "swaga")
        fill_by_label(page, "root directory", "fashion-store/backend")

        # Language: open current runtime and pick Python
        for label in ("Docker", "Node", "Python"):
            loc = page.get_by_text(label, exact=True)
            if loc.count():
                try:
                    loc.first.click()
                    time.sleep(1)
                    break
                except Exception as e:
                    log(f"runtime click {label}: {e}")
        for opt in ("Python 3", "Python"):
            loc = page.get_by_role("option", name=re.compile(opt, re.I))
            if not loc.count():
                loc = page.get_by_text(opt, exact=False)
            if loc.count():
                try:
                    loc.first.click()
                    log(f"chose runtime {opt}")
                    time.sleep(1)
                    break
                except Exception as e:
                    log(f"opt {opt}: {e}")

        # Free compute
        clicked_free = False
        for sel in (
            page.get_by_text(re.compile(r"^Free$")),
            page.get_by_text(re.compile(r"\$0\s*/\s*month")),
            page.get_by_text("Free", exact=True),
        ):
            if sel.count():
                try:
                    sel.first.click()
                    clicked_free = True
                    log("selected Free plan")
                    break
                except Exception as e:
                    log(f"free click: {e}")
        if not clicked_free:
            log("WARN: Free plan not clicked")

        # Build/start (appear for Python)
        fill_by_label(page, "build command", "pip install -r requirements.txt && python seed.py")
        fill_by_label(page, "build", "pip install -r requirements.txt && python seed.py")
        fill_by_label(page, "start command", "gunicorn -b 0.0.0.0:$PORT -w 2 run:app")
        fill_by_label(page, "start", "gunicorn -b 0.0.0.0:$PORT -w 2 run:app")

        # Clear Dockerfile path if set (Python native)
        fill_by_label(page, "dockerfile", "")

        shot(page, "render-after-fill.png")

        # Deploy / Create
        for label in (
            "Deploy Web Service",
            "Create Web Service",
            "Create Service",
            "Deploy",
            "Create",
        ):
            btn = page.get_by_role("button", name=re.compile(rf"^{label}$|{label}", re.I))
            if btn.count():
                try:
                    btn.first.click()
                    log(f"clicked {label}")
                    time.sleep(5)
                    break
                except Exception as e:
                    log(f"button {label}: {e}")

        shot(page, "render-after-create-click.png")
        log(f"page={page.url}")

        public = None
        for i in range(48):  # up to ~8 min
            kill_cookies(page)
            body = ""
            try:
                body = page.inner_text("body")
            except Exception:
                pass
            html = ""
            try:
                html = page.content()
            except Exception:
                pass
            urls = re.findall(r"https://[a-z0-9.-]+\.onrender\.com", html + "\n" + body, flags=re.I)
            urls = [u.rstrip("./") for u in dict.fromkeys(urls)]
            if urls:
                public = urls[0]
                log(f"candidate {public}")
            low = body.lower()
            if public and any(x in low for x in ("live", "deploy succeeded", "your service is live")):
                log("deploy live")
                break
            if i % 3 == 0:
                shot(page, f"render-deploy-wait-{i:02d}.png")
            # follow service link if present
            if "web/" in page.url and public is None:
                log(f"on service page {page.url}")
            time.sleep(10)

        shot(page, "render-final.png")
        (OUT / "render-public-url.txt").write_text(public or "", encoding="utf-8")
        (OUT / "render-deploy-meta.json").write_text(
            json.dumps({"public_url": public, "page_url": page.url}, indent=2),
            encoding="utf-8",
        )
        log(f"DONE public_url={public}")
        return 0 if public else 3


if __name__ == "__main__":
    raise SystemExit(main())
