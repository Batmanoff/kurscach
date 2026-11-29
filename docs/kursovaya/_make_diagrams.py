"""Generate schematic figures for coursework (lifecycle, ER, use-case)."""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Ellipse, Rectangle

STORE = Path(
    r"C:\Users\batma\AppData\Local\Cursor\AgentStores\cursor_agent_stores"
    r"\bc-d722bd0a-0447-4b63-aad2-3cd2e9b5400f\files\media\kursovaya"
)
REPO = Path(r"C:\Users\batma\Projects\kurscach\docs\kursovaya\media")
STORE.mkdir(parents=True, exist_ok=True)
REPO.mkdir(parents=True, exist_ok=True)


def save(fig, name: str) -> None:
    for d in (STORE, REPO):
        fig.savefig(d / name, dpi=160, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("ok", name)


def fig1_lifecycle():
    fig, ax = plt.subplots(figsize=(11, 3.2))
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 3)
    ax.axis("off")
    steps = [
        (0.4, "Каталог"),
        (2.2, "Корзина"),
        (4.0, "Checkout\n+ ПВЗ"),
        (5.9, "Оплата\nСБП"),
        (7.7, "paid /\nсборка"),
        (9.5, "Доставка\n/ выдача"),
    ]
    for i, (x, label) in enumerate(steps):
        box = FancyBboxPatch(
            (x, 1.0), 1.5, 1.1, boxstyle="round,pad=0.05,rounding_size=0.15",
            facecolor="#F4F4F0", edgecolor="#111", linewidth=1.2,
        )
        ax.add_patch(box)
        ax.text(x + 0.75, 1.55, label, ha="center", va="center", fontsize=9)
        if i < len(steps) - 1:
            ax.annotate(
                "", xy=(steps[i + 1][0] - 0.05, 1.55), xytext=(x + 1.55, 1.55),
                arrowprops=dict(arrowstyle="->", color="#111", lw=1.2),
            )
    ax.set_title("Рисунок 1. Жизненный цикл заказа в ИС «Swaga»", fontsize=11, pad=8)
    save(fig, "fig01-lifecycle.png")


def _entity(ax, x, y, w, h, title, fields):
    ax.add_patch(Rectangle((x, y), w, h, fill=True, facecolor="#fff", edgecolor="#111", lw=1))
    ax.add_patch(Rectangle((x, y + h - 0.35), w, 0.35, fill=True, facecolor="#E8E8E4", edgecolor="#111", lw=1))
    ax.text(x + w / 2, y + h - 0.18, title, ha="center", va="center", fontsize=8, fontweight="bold")
    for i, f in enumerate(fields):
        ax.text(x + 0.08, y + h - 0.55 - i * 0.28, f, ha="left", va="center", fontsize=7)


def fig2_er_logical():
    fig, ax = plt.subplots(figsize=(11, 6.5))
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 7)
    ax.axis("off")
    _entity(ax, 0.3, 4.5, 2.4, 2.0, "User", ["id", "email", "role", "…"])
    _entity(ax, 3.2, 4.5, 2.4, 2.0, "Product", ["id", "name", "brand", "price", "category"])
    _entity(ax, 6.1, 4.5, 2.4, 2.0, "ProductVariant", ["id", "size", "color", "stock"])
    _entity(ax, 8.8, 4.5, 2.0, 2.0, "Category", ["id", "slug", "name"])
    _entity(ax, 0.3, 1.5, 2.4, 2.2, "Order", ["id", "status", "shipping", "pvz", "total"])
    _entity(ax, 3.2, 1.5, 2.4, 2.2, "OrderItem", ["order_id", "variant_id", "qty", "price"])
    _entity(ax, 6.1, 1.5, 2.4, 2.2, "Payment", ["id", "provider", "status", "amount"])
    _entity(ax, 8.8, 1.5, 2.0, 2.2, "Cart / Fav", ["user_id", "items"])
    for a, b in [((2.7, 5.5), (3.2, 5.5)), ((5.6, 5.5), (6.1, 5.5)), ((8.5, 5.5), (8.8, 5.5)),
                 ((1.5, 4.5), (1.5, 3.7)), ((4.4, 4.5), (4.4, 3.7)), ((4.4, 1.5), (7.3, 2.6))]:
        ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="-", color="#444", lw=0.9))
    ax.set_title("Рисунок 2. ER-диаграмма логической модели данных ИС «Swaga»", fontsize=11, pad=8)
    save(fig, "fig02-er-logical.png")


def fig3_er_physical():
    fig, ax = plt.subplots(figsize=(11, 6.5))
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 7)
    ax.axis("off")
    tables = [
        (0.2, 5.0, "users", ["PK id", "email UK", "password_hash", "is_admin"]),
        (3.0, 5.0, "products", ["PK id", "slug UK", "category_id FK", "supplier_sku"]),
        (5.8, 5.0, "product_variants", ["PK id", "product_id FK", "stock", "sku"]),
        (8.6, 5.0, "categories", ["PK id", "slug UK", "sort_order"]),
        (0.2, 1.8, "orders", ["PK id", "user_id FK", "public_id", "status", "pvz_*"]),
        (3.0, 1.8, "order_items", ["PK id", "order_id FK", "variant_id FK"]),
        (5.8, 1.8, "payments", ["PK id", "order_id FK", "provider", "status"]),
        (8.6, 1.8, "carts / favorites", ["PK id", "user_id FK", "…"]),
    ]
    for x, y, title, fields in tables:
        _entity(ax, x, y, 2.2, 1.8, title, fields)
    ax.set_title("Рисунок 3. ER-диаграмма физической модели БД ИС «Swaga»", fontsize=11, pad=8)
    save(fig, "fig03-er-physical.png")


def fig4_usecase():
    fig, ax = plt.subplots(figsize=(10, 7))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.axis("off")
    ax.add_patch(Ellipse((1.2, 6.2), 1.6, 0.9, facecolor="#F4F4F0", edgecolor="#111"))
    ax.text(1.2, 6.2, "Гость", ha="center", va="center", fontsize=9)
    ax.add_patch(Ellipse((1.2, 4.0), 1.8, 0.9, facecolor="#F4F4F0", edgecolor="#111"))
    ax.text(1.2, 4.0, "Покупатель", ha="center", va="center", fontsize=9)
    ax.add_patch(Ellipse((1.2, 1.8), 1.6, 0.9, facecolor="#F4F4F0", edgecolor="#111"))
    ax.text(1.2, 1.8, "Админ", ha="center", va="center", fontsize=9)
    cases = [
        (5.5, 7.0, "Просмотр каталога"),
        (5.5, 6.1, "Карточка товара"),
        (5.5, 5.2, "Корзина / избранное"),
        (5.5, 4.3, "Оформление + ПВЗ"),
        (5.5, 3.4, "Оплата СБП"),
        (5.5, 2.5, "Личный кабинет"),
        (5.5, 1.6, "Управление заказами"),
        (5.5, 0.7, "Управление товарами"),
    ]
    for x, y, label in cases:
        ax.add_patch(Ellipse((x, y), 3.6, 0.7, facecolor="#fff", edgecolor="#111"))
        ax.text(x, y, label, ha="center", va="center", fontsize=8)
    for y in (7.0, 6.1):
        ax.plot([2.0, 3.7], [6.2, y], color="#444", lw=0.8)
    for y in (5.2, 4.3, 3.4, 2.5):
        ax.plot([2.1, 3.7], [4.0, y], color="#444", lw=0.8)
    for y in (1.6, 0.7):
        ax.plot([2.0, 3.7], [1.8, y], color="#444", lw=0.8)
    ax.set_title("Рисунок 4. Диаграмма вариантов использования ИС «Swaga»", fontsize=11, pad=8)
    save(fig, "fig04-usecase.png")


if __name__ == "__main__":
    fig1_lifecycle()
    fig2_er_logical()
    fig3_er_physical()
    fig4_usecase()
