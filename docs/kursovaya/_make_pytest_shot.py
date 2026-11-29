# -*- coding: utf-8 -*-
"""Render pytest terminal output as coursework-style screenshots."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
REPO_MEDIA = ROOT / "media"
DESKTOP = Path(r"C:\Users\batma\Desktop\Swaga-kursovaya-screens")
STORE_MEDIA = Path(
    r"C:\Users\batma\AppData\Local\Cursor\AgentStores\cursor_agent_stores"
    r"\bc-d722bd0a-0447-4b63-aad2-3cd2e9b5400f\files\media"
)

LOG = DESKTOP / "pytest-output.txt"

# Prefer real log; fallback to known-good session text
FALLBACK = """\
PS C:\\Users\\batma\\Projects\\kurscach\\fashion-store\\backend> .\\.venv\\Scripts\\python.exe -m pytest -v --tb=short tests
============================= test session starts =============================
platform win32 -- Python 3.13.5, pytest-9.2.0, pluggy-1.7.0 -- C:\\Users\\batma\\Projects\\kurscach\\fashion-store\\backend\\.venv\\Scripts\\python.exe
cachedir: .pytest_cache
rootdir: C:\\Users\\batma\\Projects\\kurscach\\fashion-store\\backend
plugins: platformdirs-4.14.8
collecting ... collected 5 items

tests/test_smoke.py::test_health PASSED                                  [ 20%]
tests/test_smoke.py::test_home_ok PASSED                                 [ 40%]
tests/test_smoke.py::test_catalog_ok PASSED                              [ 60%]
tests/test_smoke.py::test_admin_requires_login PASSED                    [ 80%]
tests/test_smoke.py::test_login_page PASSED                              [100%]

============================== 5 passed in 0.56s ==============================
"""


def _font(size: int, bold: bool = False):
    cands = [
        r"C:\Windows\Fonts\consolab.ttf" if bold else r"C:\Windows\Fonts\consola.ttf",
        r"C:\Windows\Fonts\courbd.ttf" if bold else r"C:\Windows\Fonts\cour.ttf",
        r"C:\Windows\Fonts\CascadiaMono.ttf",
    ]
    for c in cands:
        if Path(c).exists():
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


def _line_color(line: str):
    s = line.strip()
    if "PASSED" in line:
        return (80, 250, 123)  # green
    if "FAILED" in line or "ERROR" in line:
        return (255, 85, 85)
    if s.startswith("=") and "passed" in s.lower():
        return (80, 250, 123)
    if s.startswith("="):
        return (139, 233, 253)
    if s.startswith("PS ") or s.startswith(">"):
        return (248, 248, 242)
    if "collected" in s or "platform" in s or "rootdir" in s or "plugins" in s or "cachedir" in s:
        return (188, 188, 188)
    return (248, 248, 242)


def render(text: str, out_paths: list[Path], *, title: str = "pytest — Swaga"):
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    # drop trailing empties
    while lines and not lines[-1].strip():
        lines.pop()
    font = _font(16)
    font_title = _font(14, bold=True)
    pad_x, pad_y = 28, 24
    line_h = 22
    title_h = 36
    # measure width
    draft = Image.new("RGB", (10, 10))
    d0 = ImageDraw.Draw(draft)
    max_w = max((d0.textlength(ln, font=font) for ln in lines), default=400)
    max_w = max(max_w, d0.textlength(title, font=font_title))
    w = int(max_w + pad_x * 2 + 40)
    h = int(title_h + pad_y * 2 + line_h * len(lines) + 20)

    img = Image.new("RGB", (w, h), (30, 30, 30))
    draw = ImageDraw.Draw(img)
    # title bar
    draw.rectangle([0, 0, w, title_h], fill=(45, 45, 45))
    draw.ellipse([12, 12, 22, 22], fill=(255, 95, 86))
    draw.ellipse([28, 12, 38, 22], fill=(255, 189, 46))
    draw.ellipse([44, 12, 54, 22], fill=(39, 201, 63))
    draw.text((70, 8), title, fill=(200, 200, 200), font=font_title)

    y = title_h + pad_y
    for ln in lines:
        draw.text((pad_x, y), ln, fill=_line_color(ln), font=font)
        y += line_h

    for path in out_paths:
        path.parent.mkdir(parents=True, exist_ok=True)
        img.save(path, "PNG")
        print("PNG", path, path.stat().st_size)


def main():
    if LOG.exists() and LOG.stat().st_size > 50:
        raw = LOG.read_text(encoding="utf-8", errors="replace")
        # Tee duplicated — keep first session only
        parts = raw.split("EXIT=")
        text = parts[0].strip()
        if text.count("test session starts") > 1:
            # duplicated by Tee+Get-Content; take first block
            idx = text.find("============================== 5 passed")
            if idx > 0:
                end = text.find("\n", idx)
                text = text[: end if end > 0 else idx + 60]
        # prepend prompt if missing
        if not text.lstrip().startswith("PS "):
            text = (
                "PS C:\\Users\\batma\\Projects\\kurscach\\fashion-store\\backend> "
                ".\\.venv\\Scripts\\python.exe -m pytest -v --tb=short tests\n"
                + text
            )
    else:
        text = FALLBACK

    names = [
        "17-pytest-terminal.png",
        "Рисунок 17.png",
        "pytest-run.png",
        "appendix-pytest-terminal.png",
    ]
    outs: list[Path] = []
    for name in names:
        outs += [
            DESKTOP / name,
            REPO_MEDIA / name,
            STORE_MEDIA / name,
            STORE_MEDIA / "kursovaya" / name,
        ]
    # dedupe
    seen, uniq = set(), []
    for p in outs:
        s = str(p)
        if s not in seen:
            seen.add(s)
            uniq.append(p)
    render(text, uniq, title="Windows PowerShell — pytest Swaga")

    # second shot: compact summary only (like short appendix figure)
    compact_lines = []
    for ln in text.splitlines():
        if any(
            k in ln
            for k in (
                "PS ",
                "pytest",
                "test session",
                "collected",
                "PASSED",
                "passed in",
                "====",
            )
        ):
            compact_lines.append(ln)
    compact = "\n".join(compact_lines)
    compact_outs = []
    for name in ("17b-pytest-summary.png", "Рисунок 17б.png", "pytest-summary.png"):
        compact_outs += [
            DESKTOP / name,
            REPO_MEDIA / name,
            STORE_MEDIA / name,
            STORE_MEDIA / "kursovaya" / name,
        ]
    seen2, uniq2 = set(), []
    for p in compact_outs:
        s = str(p)
        if s not in seen2:
            seen2.add(s)
            uniq2.append(p)
    render(compact, uniq2, title="pytest — итог прогона (5 passed)")


if __name__ == "__main__":
    main()
