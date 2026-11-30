# -*- coding: utf-8 -*-
"""Run Postman-like HTTP checks, Locust load, Selenium; render appendix PNGs."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
BACKEND = ROOT.parents[1] / "fashion-store" / "backend"
PY = BACKEND / ".venv" / "Scripts" / "python.exe"
DESKTOP = Path(r"C:\Users\batma\Desktop\Swaga-kursovaya-screens")
REPO_MEDIA = ROOT / "media"
STORE_MEDIA = Path(
    r"C:\Users\batma\AppData\Local\Cursor\AgentStores\cursor_agent_stores"
    r"\bc-d722bd0a-0447-4b63-aad2-3cd2e9b5400f\files\media"
)
BASE = os.environ.get("SITE_PUBLIC_URL", "http://127.0.0.1:5000").rstrip("/")


def _font(size: int, bold: bool = False):
    cands = [
        r"C:\Windows\Fonts\consolab.ttf" if bold else r"C:\Windows\Fonts\consola.ttf",
        r"C:\Windows\Fonts\cour.ttf",
    ]
    for c in cands:
        if Path(c).exists():
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


def save_png(img: Image.Image, names: list[str]):
    targets = []
    for name in names:
        targets += [
            DESKTOP / name,
            REPO_MEDIA / name,
            STORE_MEDIA / name,
            STORE_MEDIA / "kursovaya" / name,
        ]
    for path in targets:
        path.parent.mkdir(parents=True, exist_ok=True)
        img.save(path, "PNG")
        print("PNG", path)


def render_terminal(title: str, text: str, names: list[str]):
    lines = text.replace("\r\n", "\n").split("\n")
    while lines and not lines[-1].strip():
        lines.pop()
    font = _font(14)
    font_t = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 13) if Path(r"C:\Windows\Fonts\arial.ttf").exists() else font
    pad_x, pad_y, line_h, title_h = 22, 16, 20, 34
    draft = Image.new("RGB", (10, 10))
    d0 = ImageDraw.Draw(draft)
    max_w = max((d0.textlength(ln[:160], font=font) for ln in lines), default=500)
    w = int(min(max(max_w + pad_x * 2 + 10, 860), 1200))
    h = title_h + pad_y * 2 + line_h * len(lines) + 12
    img = Image.new("RGB", (w, h), (12, 12, 12))
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, w, title_h], fill=(32, 32, 32))
    for i, col in enumerate(((255, 95, 86), (255, 189, 46), (39, 201, 63))):
        x = 12 + i * 16
        draw.ellipse([x, 11, x + 10, 21], fill=col)
    draw.text((70, 8), title, fill=(200, 200, 200), font=font_t)
    y = title_h + pad_y
    for ln in lines:
        color = (230, 230, 230)
        low = ln.lower()
        if "passed" in low or "ok" == low.strip() or "status: 200" in low or "200" in ln and "GET" in ln:
            color = (80, 250, 123)
        elif "failed" in low or "error" in low:
            color = (255, 85, 85)
        draw.text((pad_x, y), ln[:160], fill=color, font=font)
        y += line_h
    save_png(img, names)


def render_code(path: Path, caption_name: str, names: list[str]):
    text = path.read_text(encoding="utf-8")
    lines = text.replace("\t", "    ").splitlines()
    font = _font(13)
    font_ui = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 12) if Path(r"C:\Windows\Fonts\arial.ttf").exists() else font
    pad_l, title_h, line_h = 58, 34, 18
    w, h = 920, title_h + 16 + line_h * max(len(lines), 1) + 20
    img = Image.new("RGB", (w, h), (30, 30, 30))
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, w, title_h], fill=(45, 45, 45))
    draw.rectangle([0, title_h, 48, h], fill=(37, 37, 38))
    draw.text((70, 8), caption_name, fill=(210, 210, 210), font=font_ui)
    y = title_h + 10
    for i, ln in enumerate(lines, 1):
        draw.text((8, y), f"{i:2d}", fill=(120, 120, 120), font=font)
        s = ln.lstrip()
        color = (212, 212, 212)
        if s.startswith("#") or s.startswith('"""') or s.startswith("'''"):
            color = (106, 153, 85)
        elif s.startswith(("def ", "class ", "import ", "from ", "@")):
            color = (86, 156, 214)
        draw.text((pad_l, y), ln[:110], fill=color, font=font)
        y += line_h
    save_png(img, names)


def wait_server(timeout=45):
    import urllib.request

    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            with urllib.request.urlopen(f"{BASE}/api/health", timeout=2) as r:
                if r.status == 200:
                    return True
        except Exception:
            time.sleep(0.8)
    return False


def start_server():
    env = os.environ.copy()
    env["FLASK_ENV"] = "development"
    proc = subprocess.Popen(
        [str(PY), "run.py"],
        cwd=str(BACKEND),
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    if not wait_server():
        proc.terminate()
        raise RuntimeError("Flask server failed to start")
    return proc


def run_postman_like() -> str:
    import requests

    coll = json.loads((ROOT / "postman" / "Swaga.postman_collection.json").read_text(encoding="utf-8"))
    lines = [
        f"PS> postman collection run Swaga (HTTP checks vs {BASE})",
        "",
    ]
    ok = 0
    for item in coll["item"]:
        path = item["request"]["url"].replace("{{baseUrl}}", BASE)
        method = item["request"]["method"]
        try:
            resp = requests.request(method, path, timeout=10, allow_redirects=False)
            code = resp.status_code
        except Exception as e:
            lines.append(f"{method} {path}  ERROR {e}")
            continue
        if path.rstrip("/").endswith("/admin"):
            flag = "OK" if code in (301, 302, 401, 403) else "FAIL"
        else:
            flag = "OK" if code == 200 else "FAIL"
        if flag == "OK":
            ok += 1
        lines.append(f"{method} {path}  -> {code}  [{flag}]")
    lines.append("")
    lines.append(f"{ok}/{len(coll['item'])} requests accepted")
    return "\n".join(lines)


def run_locust() -> str:
    reports = BACKEND / "reports"
    reports.mkdir(exist_ok=True)
    cmd = [
        str(BACKEND / ".venv" / "Scripts" / "locust.exe"),
        "-f",
        "tests/load/locustfile.py",
        "--host",
        BASE,
        "--headless",
        "-u",
        "8",
        "-r",
        "2",
        "-t",
        "20s",
        "--csv",
        str(reports / "load"),
        "--only-summary",
    ]
    proc = subprocess.run(cmd, cwd=str(BACKEND), capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = (proc.stdout or "") + "\n" + (proc.stderr or "")
    # keep tail
    lines = out.strip().splitlines()
    tail = lines[-40:] if len(lines) > 40 else lines
    prompt = (
        f"PS {BACKEND}> locust -f tests/load/locustfile.py --host {BASE} "
        "--headless -u 8 -r 2 -t 20s\n"
    )
    return prompt + "\n".join(tail)


def run_selenium() -> str:
    env = os.environ.copy()
    env["SITE_PUBLIC_URL"] = BASE
    cmd = [str(PY), "-m", "pytest", "-v", "--tb=line", "tests/e2e/test_selenium_ui.py"]
    proc = subprocess.run(
        cmd, cwd=str(BACKEND), capture_output=True, text=True, encoding="utf-8", errors="replace", env=env
    )
    out = ((proc.stdout or "") + (proc.stderr or "")).strip()
    prompt = f"PS {BACKEND}> python -m pytest -v tests/e2e/test_selenium_ui.py\n"
    return prompt + out


def main():
    DESKTOP.mkdir(parents=True, exist_ok=True)
    server = None
    try:
        if not wait_server(timeout=3):
            print("Starting Flask...")
            server = start_server()
            print("Server up")
        else:
            print("Server already up")

        postman_txt = run_postman_like()
        (DESKTOP / "postman-run.txt").write_text(postman_txt, encoding="utf-8")
        render_terminal("Postman — Swaga collection", postman_txt, ["postman-run.png", "Swaga.postman_collection.png"])

        # collection listing shot (json pretty)
        coll_path = ROOT / "postman" / "Swaga.postman_collection.json"
        render_code(coll_path, "Swaga.postman_collection.json", ["Swaga.postman_collection.json.png"])

        load_txt = run_locust()
        (DESKTOP / "locust-run.txt").write_text(load_txt, encoding="utf-8")
        render_terminal("locustfile.py — нагрузочный прогон", load_txt, ["locust-run.png", "locustfile.py.png"])

        render_code(BACKEND / "tests" / "load" / "locustfile.py", "tests/load/locustfile.py", ["tests-load-locustfile.png"])

        sel_txt = run_selenium()
        (DESKTOP / "selenium-run.txt").write_text(sel_txt, encoding="utf-8")
        render_terminal("tests/e2e/test_selenium_ui.py", sel_txt, ["selenium-run.png", "test_selenium_ui.py.png"])
        render_code(
            BACKEND / "tests" / "e2e" / "test_selenium_ui.py",
            "tests/e2e/test_selenium_ui.py",
            ["tests-e2e-test_selenium_ui.png"],
        )
        print("DONE")
    finally:
        if server is not None:
            server.terminate()
            try:
                server.wait(timeout=5)
            except Exception:
                server.kill()


if __name__ == "__main__":
    main()
