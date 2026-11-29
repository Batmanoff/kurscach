"""Redraw coursework scheme figures in a clean diagrams.net / draw.io look."""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Ellipse, Rectangle, Circle
from matplotlib.lines import Line2D

OUT_DIRS = [
    Path(r"C:\Users\batma\Projects\kurscach\docs\kursovaya\media"),
    Path(r"C:\Users\batma\Desktop\Swaga-kursovaya-screens"),
    Path(
        r"C:\Users\batma\AppData\Local\Cursor\AgentStores\cursor_agent_stores"
        r"\bc-d722bd0a-0447-4b63-aad2-3cd2e9b5400f\files\media\kursovaya"
    ),
    Path(
        r"C:\Users\batma\AppData\Local\Cursor\AgentStores\cursor_agent_stores"
        r"\bc-d722bd0a-0447-4b63-aad2-3cd2e9b5400f\files\media"
    ),
]

HEADER = "#F5F5F5"
EDGE = "#666666"
TEXT = "#333333"
TITLE = "#111111"
BG = "#FFFFFF"
ACCENT = "#DAE8FC"  # draw.io light blue entity fill sometimes
HEADER_FILL = "#E8E8E8"


def save(fig, names: list[str]) -> None:
    import tempfile
    import shutil

    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
        tmp_path = Path(tmp.name)
    fig.savefig(tmp_path, dpi=180, bbox_inches="tight", facecolor=BG, edgecolor="none")
    for d in OUT_DIRS:
        d.mkdir(parents=True, exist_ok=True)
        for name in names:
            path = d / name
            try:
                if path.exists():
                    path.unlink()
            except OSError:
                pass
            shutil.copy2(tmp_path, path)
            print("wrote", path)
    tmp_path.unlink(missing_ok=True)


def entity(ax, x, y, w, h, title, fields, fontsize=8.5):
    """draw.io-like entity: grey header + white body + bottom attributes."""
    body = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="square,pad=0",
        facecolor=BG, edgecolor=EDGE, linewidth=1.2, zorder=2,
    )
    ax.add_patch(body)
    header_h = 0.42
    head = Rectangle((x, y + h - header_h), w, header_h, facecolor=HEADER_FILL, edgecolor=EDGE, linewidth=1.2, zorder=3)
    ax.add_patch(head)
    # divider under header
    ax.plot([x, x + w], [y + h - header_h, y + h - header_h], color=EDGE, lw=1.2, zorder=4)
    ax.text(x + w / 2, y + h - header_h / 2, title, ha="center", va="center", fontsize=9, fontweight="bold", color=TITLE, zorder=5)
    for i, f in enumerate(fields):
        ax.text(x + 0.12, y + h - header_h - 0.28 - i * 0.32, f, ha="left", va="center", fontsize=fontsize, color=TEXT, family="DejaVu Sans Mono", zorder=5)
    return (x, y, w, h)


def ortho_connect(ax, x1, y1, x2, y2, via=None, label=None, label_pos=None):
    """Orthogonal polyline from (x1,y1) to (x2,y2). via = list of intermediate points."""
    pts = [(x1, y1)]
    if via:
        pts.extend(via)
    pts.append((x2, y2))
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    ax.plot(xs, ys, color=EDGE, lw=1.15, solid_capstyle="butt", zorder=1)
    if label:
        lx, ly = label_pos if label_pos else ((x1 + x2) / 2, (y1 + y2) / 2)
        ax.text(lx, ly, label, fontsize=7, color="#444", ha="center", va="center",
                bbox=dict(boxstyle="round,pad=0.15", facecolor="white", edgecolor="none", alpha=0.9), zorder=6)


def fig1_lifecycle():
    fig, ax = plt.subplots(figsize=(12.5, 3.4))
    ax.set_xlim(0, 12.5)
    ax.set_ylim(0, 3.4)
    ax.axis("off")
    ax.set_facecolor(BG)
    steps = [
        (0.35, "Каталог\nи выбор"),
        (2.45, "Корзина"),
        (4.35, "Checkout\n+ ПВЗ"),
        (6.35, "Оплата\nСБП"),
        (8.35, "Статус\npaid"),
        (10.35, "Выдача\n/ доставка"),
    ]
    boxes = []
    for x, label in steps:
        box = FancyBboxPatch(
            (x, 1.05), 1.7, 1.25,
            boxstyle="round,pad=0.02,rounding_size=0.08",
            facecolor="#DAE8FC", edgecolor="#6C8EBF", linewidth=1.3, zorder=2,
        )
        ax.add_patch(box)
        ax.text(x + 0.85, 1.67, label, ha="center", va="center", fontsize=9, color=TITLE, zorder=3)
        boxes.append((x, 1.05, 1.7, 1.25))
    for i in range(len(boxes) - 1):
        x, y, w, h = boxes[i]
        x2, y2, w2, h2 = boxes[i + 1]
        ax.annotate(
            "",
            xy=(x2 - 0.02, y2 + h2 / 2),
            xytext=(x + w + 0.02, y + h / 2),
            arrowprops=dict(arrowstyle="-|>", color=EDGE, lw=1.3, mutation_scale=12),
            zorder=1,
        )
    ax.text(6.25, 3.05, "Рисунок 1. Жизненный цикл заказа в ИС «Swaga»", ha="center", fontsize=11, color=TITLE)
    save(fig, ["Рисунок 1.png", "fig01-lifecycle.png"])
    plt.close(fig)


def fig2_er_logical():
    fig, ax = plt.subplots(figsize=(14.0, 8.8))
    ax.set_xlim(0, 14.0)
    ax.set_ylim(0, 8.8)
    ax.axis("off")
    ax.set_facecolor(BG)

    # Top row
    entity(ax, 0.4, 6.0, 2.5, 1.9, "Category", ["id", "slug", "name", "sort_order"])
    entity(ax, 4.0, 5.8, 2.8, 2.3, "Product", ["id", "name", "brand", "price", "category_id"])
    entity(ax, 8.0, 5.8, 2.9, 2.3, "ProductVariant", ["id", "product_id", "size", "color", "stock"])

    # Mid row: User | Order | OrderItem | Payment (Payment same band, far right)
    entity(ax, 0.4, 2.85, 2.5, 2.1, "User", ["id", "email", "password_hash", "is_admin"])
    entity(ax, 3.9, 2.65, 2.7, 2.4, "Order", ["id", "user_id", "status", "shipping", "pvz", "total"])
    entity(ax, 7.5, 2.85, 2.6, 2.1, "OrderItem", ["id", "order_id", "variant_id", "qty", "price"])
    entity(ax, 11.0, 2.85, 2.5, 2.1, "Payment", ["id", "order_id", "provider", "status", "amount"])

    # Bottom
    entity(ax, 0.4, 0.35, 2.5, 1.7, "Cart", ["id", "user_id", "items…"])
    entity(ax, 3.9, 0.35, 2.5, 1.7, "Favorite", ["id", "user_id", "product_id"])

    def link(xs, ys):
        ax.plot(xs, ys, color=EDGE, lw=1.2, solid_capstyle="butt", zorder=1)

    # Category—Product
    link([2.9, 4.0], [6.95, 6.95])
    ax.text(3.2, 7.18, "1", fontsize=7, color="#444")
    ax.text(3.7, 7.18, "N", fontsize=7, color="#444")

    # Product—Variant
    link([6.8, 8.0], [6.95, 6.95])
    ax.text(7.15, 7.18, "1", fontsize=7, color="#444")
    ax.text(7.7, 7.18, "N", fontsize=7, color="#444")

    # User—Order
    link([2.9, 3.9], [3.9, 3.9])
    ax.text(3.15, 4.12, "1", fontsize=7, color="#444")
    ax.text(3.65, 4.12, "N", fontsize=7, color="#444")

    # Order—OrderItem
    link([6.6, 7.5], [3.9, 3.9])
    ax.text(6.85, 4.12, "1", fontsize=7, color="#444")
    ax.text(7.25, 4.12, "N", fontsize=7, color="#444")

    # Order 1—N Payment: down from Order, under OrderItem, up into Payment LEFT side
    link([6.6, 6.6, 11.0, 11.0], [3.5, 2.2, 2.2, 3.9])
    ax.text(7.0, 2.0, "1", fontsize=7, color="#444")
    ax.text(10.4, 2.0, "N", fontsize=7, color="#444")

    # OrderItem ↑ Variant
    link([8.8, 8.8], [4.95, 5.8])
    ax.text(9.05, 5.2, "N", fontsize=7, color="#444")
    ax.text(9.05, 5.55, "1", fontsize=7, color="#444")

    # User—Cart
    link([1.65, 1.65], [2.85, 2.05])
    ax.text(1.95, 2.4, "1:1", fontsize=7, color="#444")

    # User—Favorite via gap (x=3.35) — never through Order
    link([2.9, 3.35, 3.35, 5.15], [3.2, 3.2, 2.15, 2.15])
    ax.text(3.0, 3.4, "1", fontsize=7, color="#444")
    ax.text(4.7, 2.35, "N", fontsize=7, color="#444")

    # Favorite—Product via same gap upward
    link([3.9, 3.35, 3.35, 4.0], [1.2, 1.2, 5.8, 5.8])
    ax.text(3.0, 4.6, "N:1", fontsize=7, color="#444")

    ax.text(7.0, 8.4, "Рисунок 2. ER-диаграмма логической модели данных ИС «Swaga»", ha="center", fontsize=11, color=TITLE)
    save(fig, ["Рисунок 2.png", "fig02-er-logical.png"])
    plt.close(fig)


def fig3_er_physical():
    fig, ax = plt.subplots(figsize=(14.0, 8.8))
    ax.set_xlim(0, 14.0)
    ax.set_ylim(0, 8.8)
    ax.axis("off")
    ax.set_facecolor(BG)

    entity(ax, 0.4, 6.0, 2.6, 2.0, "categories", ["PK id", "slug UK", "name", "sort_order"])
    entity(ax, 4.1, 5.8, 2.9, 2.4, "products", ["PK id", "slug UK", "category_id FK", "brand", "base_price_rub"])
    entity(ax, 8.2, 5.8, 3.0, 2.4, "product_variants", ["PK id", "product_id FK", "sku", "size", "color", "stock"])

    entity(ax, 0.4, 2.85, 2.6, 2.2, "users", ["PK id", "email UK", "password_hash", "is_admin"])
    entity(ax, 4.0, 2.65, 2.8, 2.5, "orders", ["PK id", "user_id FK", "public_id", "status", "pvz_id", "total"])
    entity(ax, 7.6, 2.85, 2.6, 2.2, "order_items", ["PK id", "order_id FK", "variant_id FK", "qty", "price"])
    entity(ax, 11.0, 2.85, 2.5, 2.2, "payments", ["PK id", "order_id FK", "provider", "status", "amount"])

    entity(ax, 0.4, 0.35, 2.6, 1.7, "carts", ["PK id", "user_id FK UK"])
    entity(ax, 4.0, 0.35, 2.6, 1.7, "favorites", ["PK id", "user_id FK", "product_id FK"])

    def link(xs, ys):
        ax.plot(xs, ys, color=EDGE, lw=1.2, solid_capstyle="butt", zorder=1)

    link([3.0, 4.1], [7.0, 7.0])
    ax.text(3.3, 7.22, "1", fontsize=7, color="#444")
    ax.text(3.85, 7.22, "N", fontsize=7, color="#444")

    link([7.0, 8.2], [7.0, 7.0])
    ax.text(7.35, 7.22, "1", fontsize=7, color="#444")
    ax.text(7.95, 7.22, "N", fontsize=7, color="#444")

    link([3.0, 4.0], [3.95, 3.95])
    ax.text(3.25, 4.18, "1", fontsize=7, color="#444")
    ax.text(3.7, 4.18, "N", fontsize=7, color="#444")

    link([6.8, 7.6], [3.95, 3.95])
    ax.text(7.0, 4.18, "1", fontsize=7, color="#444")
    ax.text(7.35, 4.18, "N", fontsize=7, color="#444")

    link([8.9, 8.9], [5.05, 5.8])
    ax.text(9.15, 5.25, "N", fontsize=7, color="#444")
    ax.text(9.15, 5.6, "1", fontsize=7, color="#444")

    # orders → payments: under order_items, into payments LEFT
    link([6.8, 6.8, 11.0, 11.0], [3.5, 2.2, 2.2, 3.95])
    ax.text(7.2, 2.0, "1", fontsize=7, color="#444")
    ax.text(10.4, 2.0, "N", fontsize=7, color="#444")

    link([1.7, 1.7], [2.85, 2.05])
    ax.text(2.0, 2.4, "1:1", fontsize=7, color="#444")

    link([3.0, 3.35, 3.35, 5.3], [3.2, 3.2, 2.15, 2.15])
    ax.text(3.05, 3.4, "1", fontsize=7, color="#444")
    ax.text(4.8, 2.35, "N", fontsize=7, color="#444")

    link([4.0, 3.35, 3.35, 4.1], [1.2, 1.2, 5.8, 5.8])
    ax.text(3.0, 4.5, "N:1", fontsize=7, color="#444")

    ax.text(7.0, 8.4, "Рисунок 3. ER-диаграмма базы данных ИС «Swaga»", ha="center", fontsize=11, color=TITLE)
    save(fig, ["Рисунок 3.png", "fig03-er-physical.png"])
    plt.close(fig)


def fig4_usecase():
    fig, ax = plt.subplots(figsize=(12.5, 8.5))
    ax.set_xlim(0, 12.5)
    ax.set_ylim(0, 8.5)
    ax.axis("off")
    ax.set_facecolor(BG)

    # System boundary
    boundary = FancyBboxPatch(
        (3.2, 0.5), 6.4, 7.3,
        boxstyle="round,pad=0.02,rounding_size=0.1",
        facecolor="#FAFAFA", edgecolor=EDGE, linewidth=1.4, linestyle="--", zorder=0,
    )
    ax.add_patch(boundary)
    ax.text(6.4, 7.55, "ИС «Swaga»", ha="center", fontsize=10, fontweight="bold", color=TITLE)

    def actor(x, y, name):
        # stick figure-ish circle + body (draw.io actor approximation)
        ax.add_patch(Circle((x, y + 0.55), 0.22, fill=False, edgecolor=EDGE, lw=1.3, zorder=3))
        ax.plot([x, x], [y + 0.33, y - 0.05], color=EDGE, lw=1.3, zorder=3)
        ax.plot([x - 0.28, x + 0.28], [y + 0.2, y + 0.2], color=EDGE, lw=1.3, zorder=3)
        ax.plot([x, x - 0.22], [y - 0.05, y - 0.4], color=EDGE, lw=1.3, zorder=3)
        ax.plot([x, x + 0.22], [y - 0.05, y - 0.4], color=EDGE, lw=1.3, zorder=3)
        ax.text(x, y - 0.65, name, ha="center", fontsize=9, color=TITLE)

    actor(1.2, 6.2, "Гость")
    actor(1.2, 3.8, "Покупатель")
    actor(1.2, 1.4, "Админ")

    cases = [
        (6.4, 7.0, "Просмотр каталога"),
        (6.4, 6.15, "Карточка товара"),
        (6.4, 5.3, "Корзина / избранное"),
        (6.4, 4.45, "Оформление + ПВЗ"),
        (6.4, 3.6, "Оплата СБП"),
        (6.4, 2.75, "Личный кабинет"),
        (6.4, 1.9, "Управление заказами"),
        (6.4, 1.05, "Управление товарами"),
    ]
    for x, y, label in cases:
        e = Ellipse((x, y), 3.5, 0.65, facecolor="#FFFFFF", edgecolor=EDGE, lw=1.25, zorder=2)
        ax.add_patch(e)
        ax.text(x, y, label, ha="center", va="center", fontsize=8.5, color=TITLE, zorder=3)

    # Orthogonal-ish associations (horizontal then optional)
    for y in (7.0, 6.15):
        ax.plot([1.55, 4.65], [6.55, y], color=EDGE, lw=1.05, zorder=1)
    for y in (5.3, 4.45, 3.6, 2.75):
        ax.plot([1.55, 4.65], [3.8, y], color=EDGE, lw=1.05, zorder=1)
    for y in (1.9, 1.05):
        ax.plot([1.55, 4.65], [1.4, y], color=EDGE, lw=1.05, zorder=1)

    ax.text(6.25, 8.15, "Рисунок 4. Диаграмма вариантов использования ИС «Swaga»", ha="center", fontsize=11, color=TITLE)
    save(fig, ["Рисунок 4.png", "fig04-usecase.png"])
    plt.close(fig)


if __name__ == "__main__":
    fig1_lifecycle()
    fig2_er_logical()
    fig3_er_physical()
    fig4_usecase()
    print("DONE")
