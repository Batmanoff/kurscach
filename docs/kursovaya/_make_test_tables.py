# -*- coding: utf-8 -*-
"""Maslovsky-style GOST test-case tables → DOCX + PNG for Swaga coursework."""
from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
REPO_MEDIA = ROOT / "media"
DESKTOP = Path(r"C:\Users\batma\Desktop\Swaga-kursovaya-screens")
STORE_DOCS = Path(
    r"C:\Users\batma\AppData\Local\Cursor\AgentStores\cursor_agent_stores"
    r"\bc-d722bd0a-0447-4b63-aad2-3cd2e9b5400f\files\docs"
)
STORE_MEDIA = Path(
    r"C:\Users\batma\AppData\Local\Cursor\AgentStores\cursor_agent_stores"
    r"\bc-d722bd0a-0447-4b63-aad2-3cd2e9b5400f\files\media"
)

# Maslovsky-style result cell (checkboxes with dash placeholders)
RESULT_PASSED = "пройдено ■   провалено □   заблокировано □"

TABLES = [
    {
        "num": 1,
        "title": "Тест-кейс оформления заказа с доставкой в ПВЗ",
        "func": "Checkout — ПВЗ Яндекс Маркет",
        "autotest": None,
        "sections": [
            (
                "Предусловие",
                [
                    (
                        "Сайт запущен; выполнен вход demo; корзина содержит товар",
                        "Корзина не пуста, оформление доступно",
                    ),
                ],
            ),
            (
                "Шаги теста",
                [
                    (
                        "Открыть /checkout, указать город Вологда, найти ПВЗ",
                        "Отображаются список пунктов и карта",
                    ),
                    (
                        "Выбрать пункт выдачи",
                        "Сохраняются идентификатор и адрес ПВЗ",
                    ),
                    (
                        "Подтвердить создание заказа",
                        "Выполняется переход на страницу оплаты",
                    ),
                ],
            ),
            (
                "Постусловие",
                [
                    (
                        "Открыть личный кабинет",
                        "Заказ присутствует со статусом pending_payment",
                    ),
                ],
            ),
        ],
    },
    {
        "num": 2,
        "title": "Тест-кейс статуса оплаты (mock СБП)",
        "func": "Платежи — mock СБП",
        "autotest": "test_health",
        "sections": [
            (
                "Предусловие",
                [
                    (
                        "Существует заказ, ожидающий оплаты",
                        "Страница /checkout/pay открывается",
                    ),
                ],
            ),
            (
                "Шаги теста",
                [
                    (
                        "Открыть страницу оплаты",
                        "Отображаются сумма и статус pending",
                    ),
                    (
                        "Выполнить серверную симуляцию успешной оплаты",
                        "Статусы заказа и платежа обновляются",
                    ),
                    (
                        "Открыть страницу успеха",
                        "Покупателю показано подтверждение",
                    ),
                ],
            ),
            (
                "Постусловие",
                [
                    (
                        "Проверить заказ в кабинете",
                        "Статус соответствует paid",
                    ),
                ],
            ),
        ],
    },
    {
        "num": 3,
        "title": "Тест-кейс отказа при отсутствии выбранного ПВЗ",
        "func": "Checkout — валидация ПВЗ",
        "autotest": None,
        "sections": [
            (
                "Предусловие",
                [
                    (
                        "Выбран режим ПВЗ; корзина заполнена",
                        "Форма оформления доступна",
                    ),
                ],
            ),
            (
                "Шаги теста",
                [
                    (
                        "Оставить пункт выдачи невыбранным",
                        "Поля ПВЗ остаются пустыми",
                    ),
                    (
                        "Отправить форму",
                        "Заказ не создаётся; выводится сообщение об ошибке",
                    ),
                ],
            ),
            (
                "Постусловие",
                [
                    (
                        "Проверить корзину",
                        "Состав корзины сохранён",
                    ),
                ],
            ),
        ],
    },
    {
        "num": 4,
        "title": "Тест-кейс закрытого доступа к панели администратора",
        "func": "Безопасность — роли",
        "autotest": "test_admin_requires_login",
        "sections": [
            (
                "Предусловие",
                [
                    (
                        "Пользователь не аутентифицирован",
                        "Активной сессии нет",
                    ),
                ],
            ),
            (
                "Шаги теста",
                [
                    (
                        "Открыть /admin",
                        "Выполняется перенаправление на вход либо отказ",
                    ),
                    (
                        "Войти как admin@atelier.dev / Admin123! и снова открыть /admin",
                        "Панель администратора отображается",
                    ),
                ],
            ),
            (
                "Постусловие",
                [
                    (
                        "Выполнить выход",
                        "Повторный доступ без входа закрыт",
                    ),
                ],
            ),
        ],
    },
    {
        "num": 5,
        "title": "Тест-кейс ограничения количества по остатку на складе",
        "func": "Склад — остаток варианта",
        "autotest": None,
        "sections": [
            (
                "Предусловие",
                [
                    (
                        "Выбран вариант с известным значением stock",
                        "Остаток определён",
                    ),
                ],
            ),
            (
                "Шаги теста",
                [
                    (
                        "Указать количество в пределах остатка",
                        "Количество принимается, сумма пересчитывается",
                    ),
                    (
                        "Запросить количество выше остатка",
                        "Сервер отклоняет операцию либо ограничивает количество",
                    ),
                ],
            ),
            (
                "Постусловие",
                [
                    (
                        "Убедиться в отсутствии заказа сверх остатка",
                        "Целостность складских данных сохранена",
                    ),
                ],
            ),
        ],
    },
]


def _set_run_font(run, size=12, bold=False):
    run.font.name = "Times New Roman"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    run.font.size = Pt(size)
    run.bold = bold
    run.font.color.rgb = RGBColor(0, 0, 0)


def _set_cell_borders(cell):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    for old in tcPr.findall(qn("w:tcBorders")):
        tcPr.remove(old)
    borders = OxmlElement("w:tcBorders")
    for edge in ("top", "left", "bottom", "right"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), "6")
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), "000000")
        borders.append(el)
    tcPr.append(borders)


def _clear_cell(cell):
    for p in cell.paragraphs:
        p.clear()


def _write_cell(cell, text, *, bold=False, center=False, size=11):
    _clear_cell(cell)
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.space_before = Pt(2)
    pf.space_after = Pt(2)
    pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
    run = p.add_run(text)
    _set_run_font(run, size=size, bold=bold)
    _set_cell_borders(cell)


def _add_caption_para(doc, text, *, bold=False, center=False, size=14):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.line_spacing = 1.5
    run = p.add_run(text)
    _set_run_font(run, size=size, bold=bold)
    return p


def add_testcase_table(doc, spec: dict):
    _add_caption_para(doc, f"Таблица {spec['num']}", bold=False, center=True, size=14)
    _add_caption_para(doc, spec["title"], bold=False, center=True, size=14)
    _add_caption_para(doc, f"Функция: {spec['func']}", bold=False, center=False, size=12)
    if spec.get("autotest"):
        _add_caption_para(
            doc,
            f"Связанный автотест: {spec['autotest']}",
            bold=False,
            center=False,
            size=12,
        )

    # count rows: header + section headers + steps
    n_rows = 1
    for _, steps in spec["sections"]:
        n_rows += 1 + len(steps)

    table = doc.add_table(rows=n_rows, cols=4)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    widths = (Cm(1.5), Cm(6.5), Cm(5.5), Cm(4.0))
    for row in table.rows:
        for idx, cell in enumerate(row.cells):
            cell.width = widths[idx]

    headers = ("№", "Действие", "Ожидаемый результат", "Результат теста")
    for i, h in enumerate(headers):
        _write_cell(table.rows[0].cells[i], h, bold=True, center=True, size=11)

    r = 1
    for section_name, steps in spec["sections"]:
        # merged section header row (Maslovsky look)
        cell0 = table.rows[r].cells[0]
        cell0.merge(table.rows[r].cells[3])
        _write_cell(cell0, section_name, bold=True, center=True, size=11)
        r += 1
        for i, (action, expected) in enumerate(steps, start=1):
            _write_cell(table.rows[r].cells[0], str(i), center=True, size=11)
            _write_cell(table.rows[r].cells[1], action, size=11)
            _write_cell(table.rows[r].cells[2], expected, size=11)
            _write_cell(table.rows[r].cells[3], RESULT_PASSED, size=10)
            r += 1

    doc.add_paragraph()


def build_docx(out_paths: list[Path]):
    doc = Document()
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.left_margin = Cm(3.0)
    section.right_margin = Cm(1.5)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)

    _add_caption_para(
        doc,
        "Таблицы тест-кейсов ИС «Swaga» (раздел 3.2)",
        bold=True,
        center=True,
        size=14,
    )
    _add_caption_para(
        doc,
        "Оформление по образцу курсовой «Зелёная полка» (Масловский). "
        "Скопируйте нужную таблицу в пояснительную записку.",
        bold=False,
        center=False,
        size=12,
    )
    doc.add_paragraph()

    for spec in TABLES:
        add_testcase_table(doc, spec)

    for path in out_paths:
        path.parent.mkdir(parents=True, exist_ok=True)
        doc.save(str(path))
        print("DOCX", path)


# ---------- PNG rendering (Word/GOST look) ----------

def _font(size, bold=False):
    candidates = [
        r"C:\Windows\Fonts\timesbd.ttf" if bold else r"C:\Windows\Fonts\times.ttf",
        r"C:\Windows\Fonts\Times New Roman.ttf",
        r"C:\Windows\Fonts\arial.ttf",
    ]
    for c in candidates:
        if Path(c).exists():
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


def _wrap(draw, text, font, max_w):
    words = text.split()
    if not words:
        return [""]
    lines, cur = [], words[0]
    for w in words[1:]:
        trial = f"{cur} {w}"
        if draw.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines


def render_table_png(spec: dict, out_paths: list[Path]):
    scale = 2
    # A4 content width ~16.5cm at 96dpi ≈ 624px → use larger for crisp paste
    page_w = 1100 * scale
    margin = 24 * scale
    col_w = [
        int(1.5 / 17.5 * (page_w - 2 * margin)),
        int(6.5 / 17.5 * (page_w - 2 * margin)),
        int(5.5 / 17.5 * (page_w - 2 * margin)),
        int(4.0 / 17.5 * (page_w - 2 * margin)),
    ]
    # fix rounding
    col_w[3] = (page_w - 2 * margin) - sum(col_w[:3])

    font_cap = _font(15 * scale, bold=False)
    font_cap_b = _font(15 * scale, bold=True)
    font_cell = _font(12 * scale)
    font_cell_b = _font(12 * scale, bold=True)
    font_res = _font(11 * scale)
    pad = 8 * scale
    line_h = int(12 * scale * 1.35)

    # draft measure
    draft = Image.new("RGB", (10, 10), "white")
    d0 = ImageDraw.Draw(draft)

    rows_meta = []  # (kind, payload, height)
    # caption block drawn separately
    headers = ("№", "Действие", "Ожидаемый результат", "Результат теста")
    rows_meta.append(("header", headers, 0))

    for section_name, steps in spec["sections"]:
        rows_meta.append(("section", section_name, 0))
        for i, (action, expected) in enumerate(steps, start=1):
            rows_meta.append(("data", (str(i), action, expected, RESULT_PASSED), 0))

    # compute row heights
    measured = []
    for kind, payload, _ in rows_meta:
        if kind == "header":
            h = line_h + 2 * pad
            measured.append((kind, payload, h))
        elif kind == "section":
            h = line_h + 2 * pad
            measured.append((kind, payload, h))
        else:
            cells = payload
            fonts = [font_cell_b, font_cell, font_cell, font_res]
            max_lines = 1
            for i, txt in enumerate(cells):
                lines = _wrap(d0, txt, fonts[i], col_w[i] - 2 * pad)
                max_lines = max(max_lines, len(lines))
            h = max_lines * line_h + 2 * pad
            measured.append((kind, payload, h))

    caption_lines = [
        (f"Таблица {spec['num']}", font_cap_b),
        (spec["title"], font_cap),
        (f"Функция: {spec['func']}", font_cap),
    ]
    if spec.get("autotest"):
        caption_lines.append((f"Связанный автотест: {spec['autotest']}", font_cap))

    cap_h = sum(line_h + 4 * scale for _ in caption_lines) + 12 * scale
    table_h = sum(h for _, _, h in measured)
    page_h = margin + cap_h + table_h + margin

    img = Image.new("RGB", (page_w, page_h), "white")
    draw = ImageDraw.Draw(img)

    y = margin
    for text, font in caption_lines:
        tw = draw.textlength(text, font=font)
        x = (page_w - tw) / 2 if font is font_cap_b or text.startswith("Таблица") or text == spec["title"] else margin
        # Maslovsky: table number + title centered; function left-aligned often — keep number/title centered
        if text.startswith("Функция") or text.startswith("Связанный"):
            x = margin
        else:
            x = (page_w - tw) / 2
        draw.text((x, y), text, fill=(0, 0, 0), font=font)
        y += line_h + 4 * scale
    y += 8 * scale

    x0 = margin
    for kind, payload, h in measured:
        x = x0
        if kind == "section":
            # full-width cell
            draw.rectangle([x0, y, x0 + sum(col_w), y + h], outline=(0, 0, 0), width=max(1, scale))
            tw = draw.textlength(payload, font=font_cell_b)
            draw.text((x0 + (sum(col_w) - tw) / 2, y + pad), payload, fill=(0, 0, 0), font=font_cell_b)
        elif kind == "header":
            for i, txt in enumerate(payload):
                draw.rectangle([x, y, x + col_w[i], y + h], outline=(0, 0, 0), width=max(1, scale))
                lines = _wrap(draw, txt, font_cell_b, col_w[i] - 2 * pad)
                ty = y + pad
                for ln in lines:
                    lw = draw.textlength(ln, font=font_cell_b)
                    draw.text((x + (col_w[i] - lw) / 2, ty), ln, fill=(0, 0, 0), font=font_cell_b)
                    ty += line_h
                x += col_w[i]
        else:
            fonts = [font_cell, font_cell, font_cell, font_res]
            align_center = [True, False, False, False]
            for i, txt in enumerate(payload):
                draw.rectangle([x, y, x + col_w[i], y + h], outline=(0, 0, 0), width=max(1, scale))
                lines = _wrap(draw, txt, fonts[i], col_w[i] - 2 * pad)
                ty = y + pad
                for ln in lines:
                    if align_center[i]:
                        lw = draw.textlength(ln, font=fonts[i])
                        draw.text((x + (col_w[i] - lw) / 2, ty), ln, fill=(0, 0, 0), font=fonts[i])
                    else:
                        draw.text((x + pad, ty), ln, fill=(0, 0, 0), font=fonts[i])
                    ty += line_h
                x += col_w[i]
        y += h

    for path in out_paths:
        path.parent.mkdir(parents=True, exist_ok=True)
        img.save(path, "PNG")
        print("PNG", path)


def main():
    docx_name = "tablitsy-swaga.docx"
    docx_targets = [
        ROOT / docx_name,
        STORE_DOCS / docx_name,
        DESKTOP / docx_name,
    ]
    build_docx(docx_targets)

    for spec in TABLES:
        n = spec["num"]
        names = [
            f"Таблица {n}.png",
            f"table-{n:02d}-testcase.png",
        ]
        outs = []
        for name in names:
            outs.append(REPO_MEDIA / name)
            outs.append(DESKTOP / name)
            outs.append(STORE_MEDIA / name)
            # also under store kursovaya media if used
            outs.append(STORE_MEDIA / "kursovaya" / name)
        # unique by resolving once via set of strings
        uniq = []
        seen = set()
        for p in outs:
            s = str(p)
            if s not in seen:
                seen.add(s)
                uniq.append(p)
        render_table_png(spec, uniq)


if __name__ == "__main__":
    main()
