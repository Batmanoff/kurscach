from pathlib import Path
import tempfile
import shutil

from PIL import Image, ImageDraw, ImageFont


def draw_er(logical: bool = True) -> Image.Image:
    W, H = 1400, 880
    im = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(im)
    try:
        font_b = ImageFont.truetype("arialbd.ttf", 17)
        font_s = ImageFont.truetype("consola.ttf", 14)
        font_t = ImageFont.truetype("arialbd.ttf", 20)
        font = ImageFont.truetype("arial.ttf", 16)
    except Exception:
        font = font_b = font_s = font_t = ImageFont.load_default()

    def box(x, y, w, h, title, fields):
        d.rectangle([x, y, x + w, y + h], outline="#666666", width=2, fill="white")
        d.rectangle([x, y, x + w, y + 36], outline="#666666", width=2, fill="#E8E8E8")
        d.line([x, y + 36, x + w, y + 36], fill="#666666", width=2)
        tw = d.textlength(title, font=font_b)
        d.text((x + (w - tw) / 2, y + 8), title, fill="#111", font=font_b)
        for i, f in enumerate(fields):
            d.text((x + 12, y + 46 + i * 22), f, fill="#333", font=font_s)

    def ortho(*pts):
        for i in range(len(pts) - 1):
            d.line([pts[i], pts[i + 1]], fill="#666666", width=2)

    def lab(x, y, t):
        d.text((x, y), t, fill="#444", font=font)

    title = (
        "Рисунок 2. ER-диаграмма логической модели данных ИС «Swaga»"
        if logical
        else "Рисунок 3. ER-диаграмма базы данных ИС «Swaga»"
    )
    tw = d.textlength(title, font=font_t)
    d.text(((W - tw) / 2, 18), title, fill="#111", font=font_t)

    if logical:
        box(40, 80, 220, 170, "Category", ["id", "slug", "name", "sort_order"])
        box(360, 70, 250, 200, "Product", ["id", "name", "brand", "price", "category_id"])
        box(720, 70, 260, 200, "ProductVariant", ["id", "product_id", "size", "color", "stock"])
        box(40, 360, 220, 190, "User", ["id", "email", "password_hash", "is_admin"])
        box(360, 350, 250, 210, "Order", ["id", "user_id", "status", "shipping", "pvz", "total"])
        box(700, 360, 240, 190, "OrderItem", ["id", "order_id", "variant_id", "qty", "price"])
        box(1040, 360, 230, 190, "Payment", ["id", "order_id", "provider", "status", "amount"])
        box(40, 650, 220, 150, "Cart", ["id", "user_id", "items…"])
        box(360, 650, 230, 150, "Favorite", ["id", "user_id", "product_id"])
        ortho((260, 155), (360, 155))
        lab(280, 130, "1")
        lab(330, 130, "N")
        ortho((610, 155), (720, 155))
        lab(640, 130, "1")
        lab(690, 130, "N")
        ortho((260, 450), (360, 450))
        lab(285, 425, "1")
        lab(335, 425, "N")
        ortho((610, 450), (700, 450))
        lab(635, 425, "1")
        lab(675, 425, "N")
        # Order → Payment BELOW mid-row, into Payment bottom (strict ortho)
        ortho((610, 520), (610, 600), (1155, 600), (1155, 550))
        lab(700, 575, "1")
        lab(1080, 575, "N")
        ortho((850, 270), (850, 360))
        lab(865, 300, "1")
        lab(865, 330, "N")
        ortho((150, 550), (150, 650))
        lab(165, 590, "1:1")
        ortho((260, 500), (310, 500), (310, 620), (360, 620))
        lab(270, 475, "1")
        lab(330, 600, "N")
        ortho((360, 680), (310, 680), (310, 170), (360, 170))
        lab(270, 500, "N:1")
    else:
        box(40, 80, 230, 180, "categories", ["PK id", "slug UK", "name", "sort_order"])
        box(360, 70, 260, 210, "products", ["PK id", "slug UK", "category_id FK", "brand", "base_price_rub"])
        box(730, 70, 270, 210, "product_variants", ["PK id", "product_id FK", "sku", "size", "color", "stock"])
        box(40, 360, 230, 200, "users", ["PK id", "email UK", "password_hash", "is_admin"])
        box(360, 350, 260, 220, "orders", ["PK id", "user_id FK", "public_id", "status", "pvz_id", "total"])
        box(710, 360, 250, 200, "order_items", ["PK id", "order_id FK", "variant_id FK", "qty", "price"])
        box(1050, 360, 230, 200, "payments", ["PK id", "order_id FK", "provider", "status", "amount"])
        box(40, 650, 230, 150, "carts", ["PK id", "user_id FK UK"])
        box(360, 650, 240, 150, "favorites", ["PK id", "user_id FK", "product_id FK"])
        ortho((270, 160), (360, 160))
        lab(290, 135, "1")
        lab(335, 135, "N")
        ortho((620, 160), (730, 160))
        lab(650, 135, "1")
        lab(700, 135, "N")
        ortho((270, 455), (360, 455))
        lab(295, 430, "1")
        lab(340, 430, "N")
        ortho((620, 455), (710, 455))
        lab(645, 430, "1")
        lab(685, 430, "N")
        ortho((620, 530), (620, 610), (1165, 610), (1165, 560))
        lab(720, 585, "1")
        lab(1090, 585, "N")
        ortho((865, 280), (865, 360))
        lab(880, 305, "1")
        lab(880, 335, "N")
        ortho((155, 560), (155, 650))
        lab(170, 595, "1:1")
        ortho((270, 510), (315, 510), (315, 620), (360, 620))
        lab(280, 485, "1")
        lab(330, 600, "N")
        ortho((360, 680), (315, 680), (315, 175), (360, 175))
        lab(275, 500, "N:1")
    return im


def publish(src: Path, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    data = src.read_bytes()
    # Write via ASCII temp then replace — avoids intermittent errno 22 on Cyrillic paths
    tmp = dest.parent / ("_w_" + src.name)
    tmp.write_bytes(data)
    if dest.exists():
        try:
            dest.unlink()
        except OSError:
            pass
    try:
        tmp.replace(dest)
    except OSError:
        dest.write_bytes(data)
        tmp.unlink(missing_ok=True)
    print("ok", dest)


def main() -> None:
    tmp = Path(tempfile.gettempdir())
    p2 = tmp / "fig02_er.png"
    p3 = tmp / "fig03_er.png"
    draw_er(True).save(p2)
    draw_er(False).save(p3)

    dirs = [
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
    for d in dirs:
        publish(p2, d / "Рисунок 2.png")
        publish(p2, d / "fig02-er-logical.png")
        publish(p3, d / "Рисунок 3.png")
        publish(p3, d / "fig03-er-physical.png")
    store_media = Path(
        r"C:\Users\batma\AppData\Local\Cursor\AgentStores\cursor_agent_stores"
        r"\bc-d722bd0a-0447-4b63-aad2-3cd2e9b5400f\files\media"
    )
    publish(p2, store_media / "risunok-2-fixed-er.png")


if __name__ == "__main__":
    main()
