# Swaga (kurscach)

Street & sport магазин на **Python / Flask + Jinja2** (SQLite). Один процесс — без Node для основной витрины.

## Как запустить (Windows)

1. Установите **Python 3.12+** (галочка *Add to PATH*).
2. Дважды нажмите **`start.bat`**.
3. Откройте http://127.0.0.1:5000  
4. Остановка: **`stop.bat`**.

## Тесты (Windows)

Один клик из корня репо (создают/используют `fashion-store\backend\.venv`, `py -3` — не Store-заглушка):

| Батник | Что гоняет |
|---|---|
| `test-smoke.bat` | pytest `tests/test_smoke.py` (сервер не нужен) |
| `test-selenium.bat` | Selenium Edge E2E (нужен `start.bat` или `SITE_PUBLIC_URL`) |
| `test-postman.bat` | HTTP-маршруты как в Postman-коллекции (нужен стенд) |
| `test-locust.bat` | Locust headless 30с (нужен стенд) |
| `test-all.bat` | smoke, затем остальные если стенд поднят |

Логика: `run-tests.ps1` (UTF-8 с BOM). Если стенд не запущен, selenium/postman/locust завершатся с понятным сообщением.

## Учебные аккаунты

| | Email | Пароль |
|---|---|---|
| Покупатель | `demo@atelier.dev` | `Demo123!` |
| Админ | `admin@atelier.dev` | `Admin123!` |

Промокод: `WELCOME10` (опционально, поле на checkout пустое по умолчанию)

Доставка в **ПВЗ Яндекс Маркет** (карта iframe + список): [docs/YANDEX_PVZ.md](docs/YANDEX_PVZ.md)

Хостинг: [docs/HOSTING.md](docs/HOSTING.md)

Картинки каталога — Unsplash / Pexels. Бренд витрины: **Swaga**.
