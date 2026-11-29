"""Capture Swaga UI screenshots for coursework (no easter hover)."""
from __future__ import annotations

import shutil
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:5000"
STORE = Path(
    r"C:\Users\batma\AppData\Local\Cursor\AgentStores\cursor_agent_stores"
    r"\bc-d722bd0a-0447-4b63-aad2-3cd2e9b5400f\files\media\kursovaya"
)
REPO = Path(r"C:\Users\batma\Projects\kurscach\docs\kursovaya\media")
STORE.mkdir(parents=True, exist_ok=True)
REPO.mkdir(parents=True, exist_ok=True)


def save(page, name: str, full: bool = True) -> None:
    path = STORE / name
    page.screenshot(path=str(path), full_page=full)
    shutil.copy2(path, REPO / name)
    print("saved", name, path.stat().st_size)


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1440, "height": 900}, locale="ru-RU")
        page = context.new_page()

        page.goto(BASE + "/", wait_until="domcontentloaded")
        page.evaluate("() => localStorage.setItem('swaga-theme','light')")
        page.reload(wait_until="networkidle")
        save(page, "05-header-home-light.png", full=False)
        save(page, "06-home-light.png", full=True)

        page.click("[data-theme-btn='dark']")
        page.wait_for_timeout(400)
        save(page, "07-home-dark.png", full=True)
        page.click("[data-theme-btn='light']")

        page.goto(BASE + "/catalog", wait_until="networkidle")
        save(page, "08-catalog.png", full=True)

        # Normal PDP (sneakers) — not laces hover
        page.goto(BASE + "/catalog?category=shoes", wait_until="networkidle")
        link = page.locator("a[href*='/product/']").first
        href = link.get_attribute("href")
        page.goto(BASE + href, wait_until="networkidle")
        save(page, "09-product.png", full=True)

        page.goto(BASE + "/login", wait_until="domcontentloaded")
        save(page, "14-login.png", full=True)
        page.fill("input[name=email]", "demo@atelier.dev")
        page.fill("input[name=password]", "Demo123!")
        page.locator("form button[type=submit]").click()
        page.wait_for_load_state("domcontentloaded")

        page.goto(BASE + href, wait_until="networkidle")
        page.locator("button[type=submit]", has_text="В корзину").click()
        page.wait_for_load_state("domcontentloaded")
        page.goto(BASE + "/cart", wait_until="networkidle")
        save(page, "10-cart.png", full=True)

        page.goto(BASE + "/favorites", wait_until="domcontentloaded")
        save(page, "16-favorites-themes.png", full=True)

        page.goto(BASE + "/checkout", wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(2500)
        page.evaluate(
            """() => {
          const name = document.querySelector('input[name=shipping_name]');
          const phone = document.querySelector('input[name=shipping_phone]');
          const city = document.getElementById('shipping_city');
          if (name) name.value = 'Батманов Даниил';
          if (phone) phone.value = '+79001234567';
          if (city) city.value = 'Вологда';
          const id = document.getElementById('pvz_id');
          const addr = document.getElementById('pvz_address');
          if (id) id.value = 'seed-vologda-1';
          if (addr) addr.value = 'г. Вологда, ул. Мира, д. 30';
          ['pvz_work_time','pvz_lat','pvz_lon','pvz_source'].forEach((k,i)=>{
            const el=document.getElementById(k);
            if(el) el.value=['10:00-21:00','59.22','39.89','seed'][i];
          });
        }"""
        )
        btn = page.locator("#pvz-search-btn")
        if btn.count():
            btn.click()
            page.wait_for_timeout(2000)
        save(page, "11-checkout-pvz.png", full=True)

        with page.expect_navigation(timeout=30000):
            page.locator("#checkout-form button[type=submit]").click()
        page.wait_for_timeout(1200)
        save(page, "12-payment.png", full=True)

        mock = page.locator("form[action*='mock-confirm'] button")
        if mock.count():
            with page.expect_navigation():
                mock.first.click()
            page.wait_for_timeout(800)
            save(page, "13-success.png", full=True)

        page.goto(BASE + "/account", wait_until="domcontentloaded")
        logout = page.locator("form[action*='logout'] button")
        if logout.count():
            logout.first.click()
            page.wait_for_load_state("domcontentloaded")

        page.goto(BASE + "/login", wait_until="domcontentloaded")
        page.fill("input[name=email]", "admin@atelier.dev")
        page.fill("input[name=password]", "Admin123!")
        page.locator("form button[type=submit]").click()
        page.wait_for_load_state("domcontentloaded")
        page.goto(BASE + "/admin", wait_until="networkidle")
        save(page, "15-admin.png", full=True)

        page.goto(BASE + "/register", wait_until="domcontentloaded")
        save(page, "14b-register.png", full=True)

        browser.close()
        print("DONE")


if __name__ == "__main__":
    main()
