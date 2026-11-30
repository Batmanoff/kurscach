# -*- coding: utf-8 -*-
"""Appendix screenshots: code listings + pytest terminal (Maslovsky-style)."""
from __future__ import annotations

import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
BACKEND = ROOT.parents[1] / "fashion-store" / "backend"
REPO_MEDIA = ROOT / "media"
DESKTOP = Path(r"C:\Users\batma\Desktop\Swaga-kursovaya-screens")
STORE_MEDIA = Path(
    r"C:\Users\batma\AppData\Local\Cursor\AgentStores\cursor_agent_stores"
    r"\bc-d722bd0a-0447-4b63-aad2-3cd2e9b5400f\files\media"
)

PY = BACKEND / ".venv" / "Scripts" / "python.exe"


def _font(size: int, mono: bool = True, bold: bool = False):
    if mono:
        cands = [
            r"C:\Windows\Fonts\consolab.ttf" if bold else r"C:\Windows\Fonts\consola.ttf",
            r"C:\Windows\Fonts\courbd.ttf" if bold else r"C:\Windows\Fonts\cour.ttf",
        ]
    else:
        cands = [
            r"C:\Windows\Fonts\timesbd.ttf" if bold else r"C:\Windows\Fonts\times.ttf",
            r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
        ]
    for c in cands:
        if Path(c).exists():
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


def _targets(names: list[str]) -> list[Path]:
    outs: list[Path] = []
    for name in names:
        outs += [
            DESKTOP / name,
            REPO_MEDIA / name,
            STORE_MEDIA / name,
            STORE_MEDIA / "kursovaya" / name,
        ]
    seen, uniq = set(), []
    for p in outs:
        s = str(p)
        if s not in seen:
            seen.add(s)
            uniq.append(p)
    return uniq


def save_all(img: Image.Image, names: list[str]):
    for path in _targets(names):
        path.parent.mkdir(parents=True, exist_ok=True)
        img.save(path, "PNG")
        print("PNG", path, path.stat().st_size)


def render_code_listing(path: Path, title: str, figure_names: list[str]):
    text = path.read_text(encoding="utf-8")
    lines = text.replace("\t", "    ").splitlines()
    if not lines:
        lines = [""]

    font = _font(15)
    font_ui = _font(13, mono=False)
    font_ln = _font(13)
    pad_l, pad_t = 64, 48
    line_h = 22
    title_h = 36
    w = 920
    h = title_h + pad_t + line_h * len(lines) + 28

    img = Image.new("RGB", (w, h), (30, 30, 30))
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, w, title_h], fill=(45, 45, 45))
    for i, col in enumerate(((255, 95, 86), (255, 189, 46), (39, 201, 63))):
        x = 12 + i * 16
        draw.ellipse([x, 11, x + 10, 21], fill=col)
    draw.text((70, 9), title, fill=(210, 210, 210), font=font_ui)

    # gutter
    draw.rectangle([0, title_h, 52, h], fill=(37, 37, 38))
    y = title_h + 12
    for i, ln in enumerate(lines, start=1):
        draw.text((10, y), f"{i:2d}", fill=(120, 120, 120), font=font_ln)
        # naive highlight
        color = (212, 212, 212)
        s = ln.lstrip()
        if s.startswith("#"):
            color = (106, 153, 85)
        elif s.startswith(("def ", "class ", "import ", "from ", "@")):
            color = (86, 156, 214)
        elif "assert" in ln or "return" in s.split(" ")[:1]:
            color = (197, 134, 192)
        draw.text((pad_l, y), ln, fill=color, font=font)
        y += line_h

    save_all(img, figure_names)


def run_pytest() -> str:
    cmd = [str(PY), "-m", "pytest", "-v", "--tb=short", "tests"]
    proc = subprocess.run(
        cmd,
        cwd=str(BACKEND),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    out = (proc.stdout or "") + (proc.stderr or "")
    prompt = (
        "PS C:\\Users\\batma\\Projects\\kurscach\\fashion-store\\backend> "
        ".\\.venv\\Scripts\\python.exe -m pytest -v --tb=short tests\n"
    )
    return prompt + out.strip() + "\n"


def render_terminal(text: str, figure_names: list[str], title: str):
    lines = text.replace("\r\n", "\n").split("\n")
    while lines and not lines[-1].strip():
        lines.pop()
    font = _font(15)
    font_title = _font(13, mono=False)
    pad_x, pad_y = 24, 20
    line_h = 22
    title_h = 36
    draft = Image.new("RGB", (10, 10))
    d0 = ImageDraw.Draw(draft)
    max_w = max((d0.textlength(ln, font=font) for ln in lines), default=400)
    w = int(max(max_w + pad_x * 2 + 20, 880))
    h = title_h + pad_y * 2 + line_h * len(lines) + 16
    img = Image.new("RGB", (w, h), (12, 12, 12))
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, w, title_h], fill=(32, 32, 32))
    for i, col in enumerate(((255, 95, 86), (255, 189, 46), (39, 201, 63))):
        x = 12 + i * 16
        draw.ellipse([x, 11, x + 10, 21], fill=col)
    draw.text((70, 9), title, fill=(200, 200, 200), font=font_title)
    y = title_h + pad_y
    for ln in lines:
        color = (230, 230, 230)
        if "PASSED" in ln or (ln.strip().startswith("=") and "passed" in ln.lower()):
            color = (80, 250, 123)
        elif ln.strip().startswith("="):
            color = (139, 233, 253)
        elif ln.startswith("PS "):
            color = (248, 248, 242)
        draw.text((pad_x, y), ln, fill=color, font=font)
        y += line_h
    save_all(img, figure_names)
    log = DESKTOP / "pytest-output.txt"
    DESKTOP.mkdir(parents=True, exist_ok=True)
    log.write_text(text, encoding="utf-8")


def main():
    DESKTOP.mkdir(parents=True, exist_ok=True)
    render_code_listing(
        BACKEND / "tests" / "conftest.py",
        "tests/conftest.py — Swaga",
        [
            "18-listing-conftest.png",
            "Рисунок 18.png",
            "appendix-listing-conftest.png",
        ],
    )
    render_code_listing(
        BACKEND / "tests" / "test_smoke.py",
        "tests/test_smoke.py — Swaga",
        [
            "19-listing-test-smoke.png",
            "Рисунок 19.png",
            "appendix-listing-test-smoke.png",
        ],
    )
    pytest_text = run_pytest()
    render_terminal(
        pytest_text,
        [
            "17-pytest-terminal.png",
            "Рисунок 17.png",
            "pytest-run.png",
            "appendix-pytest-terminal.png",
        ],
        "Windows PowerShell — pytest Swaga",
    )
    print("DONE")


if __name__ == "__main__":
    main()
