"""Selenium UI checks (Microsoft Edge).

By default opens a real Edge window so you can see clicks (defense demo).
Headless: set SELENIUM_HEADLESS=1.

Needs a running site: SITE_PUBLIC_URL (default http://127.0.0.1:5000).
Run: python -m pytest -v tests/e2e/test_selenium_ui.py
"""
from __future__ import annotations

import os
import time

import pytest

SITE = os.environ.get("SITE_PUBLIC_URL", "http://127.0.0.1:5000").rstrip("/")
# Pause between pages so commission can see navigation
DEMO_PAUSE = float(os.environ.get("SELENIUM_DEMO_PAUSE", "1.2"))


def _headless() -> bool:
    return os.environ.get("SELENIUM_HEADLESS", "").strip().lower() in ("1", "true", "yes", "on")


def _edge_driver():
    from selenium import webdriver
    from selenium.webdriver.edge.options import Options

    options = Options()
    if _headless():
        options.add_argument("--headless=new")
        options.add_argument("--disable-gpu")
    else:
        options.add_argument("--start-maximized")
    options.add_argument("--window-size=1280,900")
    options.add_argument("--no-sandbox")
    return webdriver.Edge(options=options)


@pytest.fixture(scope="module")
def driver():
    try:
        drv = _edge_driver()
    except Exception as exc:  # pragma: no cover
        pytest.skip(f"Edge WebDriver недоступен: {exc}")
    if not _headless():
        try:
            drv.set_window_size(1280, 900)
        except Exception:
            pass
    yield drv
    drv.quit()


def _pause():
    if DEMO_PAUSE > 0:
        time.sleep(DEMO_PAUSE)


def test_home_opens(driver):
    driver.get(f"{SITE}/")
    _pause()
    assert "swaga" in driver.title.lower() or "swaga" in driver.page_source.lower()


def test_catalog_opens(driver):
    driver.get(f"{SITE}/catalog")
    _pause()
    assert driver.current_url.rstrip("/").endswith("/catalog")
    assert driver.find_elements("tag name", "body")


def test_login_page_opens(driver):
    driver.get(f"{SITE}/login")
    _pause()
    assert "/login" in driver.current_url
    assert driver.find_elements("css selector", "form, input[type='email'], input[name='email']")
