# -*- coding: utf-8 -*-
"""Rebuild Swaga §3.2 testcase tables as valid DOCX + RTF + TXT."""
from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parent
DESKTOP = Path(r"C:\Users\batma\Desktop\Swaga-kursovaya-screens")
STORE_DOCS = Path(
    r"C:\Users\batma\AppData\Local\Cursor\AgentStores\cursor_agent_stores"
    r"\bc-d722bd0a-0447-4b63-aad2-3cd2e9b5400f\files\docs"
)

# Maslovsky-style result markers (ASCII-safe dashes, no special boxes)
RESULT = "пройдено -   провалено -   заблокировано -"

TABLES = [
    {
        "num": 1,
        "title": "Тест-кейс оформления заказа с доставкой в ПВЗ",
        "func": "Функция: Checkout — ПВЗ Яндекс Маркет",
        "extra": None,
        "rows": [
            ("section", "Предусловие"),
            (
                "data",
                "1",
                "Сайт запущен; выполнен вход demo; корзина содержит товар",
                "Корзина не пуста, оформление доступно",
            ),
            ("section", "Шаги теста"),
            (
                "data",
                "1",
                "Открыть /checkout, указать город Вологда, найти ПВЗ",
                "Отображаются список пунктов и карта",
            ),
            (
                "data",
                "2",
                "Выбрать пункт выдачи",
                "Сохраняются идентификатор и адрес ПВЗ",
            ),
            (
                "data",
                "3",
                "Подтвердить создание заказа",
                "Выполняется переход на страницу оплаты",
            ),
            ("section", "Постусловие"),
            (
                "data",
                "1",
                "Открыть личный кабинет",
                "Заказ присутствует со статусом pending_payment",
            ),
        ],
    },
    {
        "num": 2,
        "title": "Тест-кейс статуса оплаты (mock СБП)",
        "func": "Функция: Платежи — mock СБП",
        "extra": "Связанный автотест: test_health",
        "rows": [
            ("section", "Предусловие"),
            (
                "data",
                "1",
                "Существует заказ, ожидающий оплаты",
                "Страница /checkout/pay открывается",
            ),
            ("section", "Шаги теста"),
            ("data", "1", "Открыть страницу оплаты", "Отображаются сумма и статус pending"),
            (
                "data",
                "2",
                "Выполнить серверную симуляцию успешной оплаты",
                "Статусы заказа и платежа обновляются",
            ),
            ("data", "3", "Открыть страницу успеха", "Покупателю показано подтверждение"),
            ("section", "Постусловие"),
            ("data", "1", "Проверить заказ в кабинете", "Статус соответствует paid"),
        ],
    },
    {
        "num": 3,
        "title": "Тест-кейс отказа при отсутствии выбранного ПВЗ",
        "func": "Функция: Checkout — валидация ПВЗ",
        "extra": None,
        "rows": [
            ("section", "Предусловие"),
            (
                "data",
                "1",
                "Выбран режим ПВЗ; корзина заполнена",
                "Форма оформления доступна",
            ),
            ("section", "Шаги теста"),
            (
                "data",
                "1",
                "Оставить пункт выдачи невыбранным",
                "Поля ПВЗ остаются пустыми",
            ),
            (
                "data",
                "2",
                "Отправить форму",
                "Заказ не создаётся; выводится сообщение об ошибке",
            ),
            ("section", "Постусловие"),
            ("data", "1", "Проверить корзину", "Состав корзины сохранён"),
        ],
    },
    {
        "num": 4,
        "title": "Тест-кейс закрытого доступа к панели администратора",
        "func": "Функция: Безопасность — роли",
        "extra": "Связанный автотест: test_admin_requires_login",
        "rows": [
            ("section", "Предусловие"),
            (
                "data",
                "1",
                "Пользователь не аутентифицирован",
                "Активной сессии нет",
            ),
            ("section", "Шаги теста"),
            (
                "data",
                "1",
                "Открыть /admin",
                "Выполняется перенаправление на вход либо отказ",
            ),
            (
                "data",
                "2",
                "Войти как admin@atelier.dev / Admin123! и снова открыть /admin",
                "Панель администратора отображается",
            ),
            ("section", "Постусловие"),
            ("data", "1", "Выполнить выход", "Повторный доступ без входа закрыт"),
        ],
    },
    {
        "num": 5,
        "title": "Тест-кейс ограничения количества по остатку на складе",
        "func": "Функция: Склад — остаток варианта",
        "extra": None,
        "rows": [
            ("section", "Предусловие"),
            (
                "data",
                "1",
                "Выбран вариант с известным значением stock",
                "Остаток определён",
            ),
            ("section", "Шаги теста"),
            (
                "data",
                "1",
                "Указать количество в пределах остатка",
                "Количество принимается, сумма пересчитывается",
            ),
            (
                "data",
                "2",
                "Запросить количество выше остатка",
                "Сервер отклоняет операцию либо ограничивает количество",
            ),
            ("section", "Постусловие"),
            (
                "data",
                "1",
                "Убедиться в отсутствии заказа сверх остатка",
                "Целостность складских данных сохранена",
            ),
        ],
    },
]


def _font(run, *, size=12, bold=False):
    run.font.name = "Times New Roman"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    run.font.size = Pt(size)
    run.bold = bold
    run.font.color.rgb = RGBColor(0x00, 0x00, 0x00)


def _para(doc, text, *, bold=False, center=False, size=14):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.5
    run = p.add_run(text)
    _font(run, size=size, bold=bold)
    return p


def _set_cell(cell, text, *, bold=False, center=False, size=11):
    # keep one paragraph
    p = cell.paragraphs[0]
    p.text = ""
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run(text)
    _font(run, size=size, bold=bold)


def build_docx(path: Path) -> None:
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.left_margin = Cm(3.0)
    sec.right_margin = Cm(1.5)
    sec.top_margin = Cm(2.0)
    sec.bottom_margin = Cm(2.0)

    _para(doc, "Таблицы тест-кейсов ИС «Swaga» (раздел 3.2)", bold=True, center=True)
    _para(
        doc,
        "Скопируйте таблицу в пояснительную записку (образец «Зелёная полка»).",
        size=12,
    )
    _para(doc, "")

    for spec in TABLES:
        _para(doc, f"Таблица {spec['num']}", center=True)
        _para(doc, spec["title"], center=True)
        _para(doc, spec["func"], size=12)
        if spec["extra"]:
            _para(doc, spec["extra"], size=12)

        n = 1 + len(spec["rows"])
        table = doc.add_table(rows=n, cols=4)
        table.style = "Table Grid"

        widths = (Cm(1.5), Cm(6.5), Cm(5.5), Cm(4.0))
        for row in table.rows:
            for i, cell in enumerate(row.cells):
                cell.width = widths[i]

        headers = ("№", "Действие", "Ожидаемый результат", "Результат теста")
        for i, h in enumerate(headers):
            _set_cell(table.rows[0].cells[i], h, bold=True, center=True)

        for r_i, row_spec in enumerate(spec["rows"], start=1):
            row = table.rows[r_i]
            if row_spec[0] == "section":
                # no merge — fill all four cells (Word-safe, like PASTE)
                label = row_spec[1]
                for c in range(4):
                    _set_cell(row.cells[c], label, bold=True, center=True)
            else:
                _, num, action, expected = row_spec
                _set_cell(row.cells[0], num, center=True)
                _set_cell(row.cells[1], action)
                _set_cell(row.cells[2], expected)
                _set_cell(row.cells[3], RESULT, size=10)

        _para(doc, "")

    path.parent.mkdir(parents=True, exist_ok=True)
    # write via temp then replace — avoids partial/locked files
    tmp = path.with_suffix(".docx.tmp")
    if tmp.exists():
        tmp.unlink()
    doc.save(str(tmp))
    if path.exists():
        path.unlink()
    tmp.replace(path)


def build_txt(path: Path) -> None:
    lines: list[str] = []
    lines.append("Таблицы тест-кейсов ИС «Swaga» (раздел 3.2)")
    lines.append("")
    for spec in TABLES:
        lines.append(f"Таблица {spec['num']}")
        lines.append(spec["title"])
        lines.append(spec["func"])
        if spec["extra"]:
            lines.append(spec["extra"])
        lines.append("")
        lines.append("№ | Действие | Ожидаемый результат | Результат теста")
        for row_spec in spec["rows"]:
            if row_spec[0] == "section":
                label = row_spec[1]
                lines.append(f"{label} | {label} | {label} | {label}")
            else:
                _, num, action, expected = row_spec
                lines.append(f"{num} | {action} | {expected} | {RESULT}")
        lines.append("")
        lines.append("")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8-sig")


def _rtf_escape(s: str) -> str:
    out = []
    for ch in s:
        code = ord(ch)
        if ch in ("\\", "{", "}"):
            out.append("\\" + ch)
        elif code < 128:
            out.append(ch)
        else:
            out.append(f"\\u{code}?")
    return "".join(out)


def build_rtf(path: Path) -> None:
    # Simple Word-compatible RTF with tables
    parts: list[str] = []
    parts.append(r"{\rtf1\ansi\ansicpg1251\deff0")
    parts.append(r"{\fonttbl{\f0 Times New Roman;}}")
    parts.append(r"\f0\fs28")
    parts.append(_rtf_escape("Таблицы тест-кейсов ИС «Swaga» (раздел 3.2)") + r"\par\par")

    for spec in TABLES:
        parts.append(r"\qc " + _rtf_escape(f"Таблица {spec['num']}") + r"\par")
        parts.append(r"\qc " + _rtf_escape(spec["title"]) + r"\par")
        parts.append(r"\ql " + _rtf_escape(spec["func"]) + r"\par")
        if spec["extra"]:
            parts.append(r"\ql " + _rtf_escape(spec["extra"]) + r"\par")
        parts.append(r"\par")

        # RTF table: each row \trowd ... \cell \row
        # column widths in twips (1 cm ≈ 567)
        cellx = [850, 4536, 7651, 9918]  # cumulative

        def row_cells(cells: list[str], bold: bool = False) -> None:
            parts.append(r"\trowd\trgaph108\trleft0")
            for x in cellx:
                parts.append(rf"\clbrdrt\brdrs\brdrw10\clbrdrl\brdrs\brdrw10\clbrdrb\brdrs\brdrw10\clbrdrr\brdrs\brdrw10\cellx{x}")
            for i, text in enumerate(cells):
                b = r"\b " if bold else ""
                be = r"\b0 " if bold else ""
                align = r"\qc " if (i == 0 or bold) else r"\ql "
                parts.append(rf"\intbl {align}{b}{_rtf_escape(text)}{be}\cell")
            parts.append(r"\row")

        row_cells(["№", "Действие", "Ожидаемый результат", "Результат теста"], bold=True)
        for row_spec in spec["rows"]:
            if row_spec[0] == "section":
                label = row_spec[1]
                row_cells([label, label, label, label], bold=True)
            else:
                _, num, action, expected = row_spec
                row_cells([num, action, expected, RESULT], bold=False)
        parts.append(r"\pard\par\par")

    parts.append("}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(parts), encoding="utf-8")


def verify_docx(path: Path) -> dict:
    assert path.exists(), path
    size = path.stat().st_size
    assert size > 5000, f"too small: {size}"
    d = Document(str(path))
    assert len(d.tables) == 5, len(d.tables)
    texts = []
    for t in d.tables:
        assert len(t.columns) == 4
        assert len(t.rows) >= 6
        blob = " | ".join(c.text.strip() for row in t.rows for c in row.cells)
        texts.append(blob)
        assert "Действие" in blob
        assert "пройдено" in blob
        assert "Предусловие" in blob
    # spot-check content from PASTE
    all_blob = "\n".join(texts)
    assert "Вологда" in all_blob
    assert "admin@atelier.dev" in all_blob
    assert "pending_payment" in all_blob
    return {"path": str(path), "size": size, "tables": len(d.tables)}


def _decode_rtf_u(text: str) -> str:
    """Turn \\uN? sequences back into characters for verification."""
    import re

    def repl(m):
        return chr(int(m.group(1)))

    return re.sub(r"\\u(-?\d+)\?", repl, text)


def verify_textish(path: Path, min_size: int = 500) -> dict:
    assert path.exists(), path
    size = path.stat().st_size
    assert size > min_size, size
    raw = path.read_text(encoding="utf-8-sig" if path.suffix == ".txt" else "utf-8")
    text = _decode_rtf_u(raw) if path.suffix.lower() == ".rtf" else raw
    assert "Таблица 1" in text and "Таблица 5" in text
    assert "Вологда" in text
    assert "пройдено" in text
    return {"path": str(path), "size": size}


def main():
    targets = [
        ROOT,
        DESKTOP,
        STORE_DOCS,
    ]
    DESKTOP.mkdir(parents=True, exist_ok=True)
    STORE_DOCS.mkdir(parents=True, exist_ok=True)

    results = []
    for folder in targets:
        docx = folder / "tablitsy-swaga.docx"
        rtf = folder / "tablitsy-swaga.rtf"
        txt = folder / "tablitsy-swaga.txt"
        build_docx(docx)
        build_rtf(rtf)
        build_txt(txt)
        results.append(verify_docx(docx))
        results.append(verify_textish(rtf, 2000))
        results.append(verify_textish(txt, 1500))
        print("OK", docx, docx.stat().st_size)
        print("OK", rtf, rtf.stat().st_size)
        print("OK", txt, txt.stat().st_size)

    # try Word COM open if available
    try:
        import win32com.client  # type: ignore

        word = win32com.client.Dispatch("Word.Application")
        word.Visible = False
        doc_path = str((ROOT / "tablitsy-swaga.docx").resolve())
        wdoc = word.Documents.Open(doc_path, ReadOnly=True)
        n_tables = wdoc.Tables.Count
        wdoc.Close(False)
        word.Quit()
        print("WORD_COM tables", n_tables)
        assert n_tables == 5
    except Exception as e:
        print("WORD_COM skip:", type(e).__name__, e)

    print("DONE", results[0])


if __name__ == "__main__":
    main()
