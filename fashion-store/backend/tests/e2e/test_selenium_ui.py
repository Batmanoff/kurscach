"""Сквозные UI-проверки Selenium (Microsoft Edge, headless).

Требуется запущенный стенд: SITE_PUBLIC_URL (по умолчанию http://127.0.0.1:5000).
Запуск: python -m pytest -v tests/e2e/test_selenium_ui.py
"""
from __future__ import annotations

import os

import pytest

SITE = os.environ.get("SITE_PUBLIC_URL", "http://127.0.0.1:5000").rstrip("/")


def _edge_driver():
    from selenium import webdriver
    from selenium.webdriver.edge.options import Options

    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1280,900")
    options.add_argument("--no-sandbox")
    return webdriver.Edge(options=options)


@pytest.fixture(scope="module")
def driver():
    try:
        drv = _edge_driver()
    except Exception as exc:  # pragma: no cover
        pytest.skip(f"Edge WebDriver недоступен: {exc}")
    yield drv
    drv.quit()


def test_home_opens(driver):
    driver.get(f"{SITE}/")
    assert "swaga" in driver.title.lower() or "swaga" in driver.page_source.lower()


def test_catalog_opens(driver):
    driver.get(f"{SITE}/catalog")
    assert driver.current_url.rstrip("/").endswith("/catalog")
    assert driver.find_elements("tag name", "body")


def test_login_page_opens(driver):
    driver.get(f"{SITE}/login")
    assert "/login" in driver.current_url
    assert driver.find_elements("css selector", "form, input[type='email'], input[name='email']")
