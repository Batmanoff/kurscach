# Пошаговое развёртывание интернет-магазина Swaga

Документ для студента: как выложить учебный магазин из репозитория  
https://github.com/Batmanoff/kurscach в сеть.

Локально достаточно `start.bat` → http://127.0.0.1:5000.  
Ниже — **VPS (Nginx + Gunicorn + HTTPS)** и кратко **Render / Railway**.

---

## 0. Что деплоить

- Каталог приложения: `fashion-store/backend`
- Витрина уже внутри Flask (Jinja2). Отдельный Node/Next.js **не нужен**
- БД: на учёбе можно SQLite; на проде желателен PostgreSQL

---

## 1. Подготовка аккаунтов

1. Аккаунт GitHub (репозиторий уже есть или сделайте fork).
2. Для VPS: аккаунт хостинга (Timeweb / Beget / Selectel / любой Linux VPS) — создать Ubuntu 22.04, запомнить IP и root/SSH-ключ.
3. Для PaaS: аккаунт Render или Railway.
4. (Опционально) Кабинет ЮKassa — shopId и секретный ключ; без них останется mock-оплата.
5. (Опционально) Домен и DNS A-запись на IP VPS.

---

## 2. Вариант A. VPS (рекомендуется для раздела 2.4 курсовой)

### 2.1. Первичный вход и пакеты

```bash
ssh root@ВАШ_IP
apt update && apt upgrade -y
apt install -y python3 python3-venv python3-pip nginx git certbot python3-certbot-nginx
```

Создайте пользователя приложения (по желанию):

```bash
adduser --disabled-password --gecos "" swaga
su - swaga
```

### 2.2. Клон репозитория

```bash
cd /home/swaga   # или /opt
git clone https://github.com/Batmanoff/kurscach.git
cd kurscach/fashion-store/backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install gunicorn
```

### 2.3. Файл окружения `.env`

Скопируйте пример и отредактируйте:

```bash
cp ../../../.env.example .env   # если файл есть в корне; иначе создайте .env вручную
nano .env
```

Минимальный набор:

| Переменная | Пример | Назначение |
|---|---|---|
| `SECRET_KEY` | длинная случайная строка | сессии Flask |
| `JWT_SECRET_KEY` | другая случайная строка | JWT API |
| `DATABASE_URL` | `postgresql+psycopg://user:pass@127.0.0.1:5432/swaga` или пусто → SQLite | БД |
| `BACKEND_URL` | `https://swaga.example.ru` | публичный URL |
| `FRONTEND_URL` | тот же URL | тот же сервис |
| `YOOKASSA_SHOP_ID` / `YOOKASSA_SECRET_KEY` | из кабинета | пусто = mock |
| `YOOKASSA_RETURN_URL` | `https://…/checkout/success` | возврат после оплаты |
| `YOOKASSA_WEBHOOK_SECRET` | секрет подписи | webhook |
| `ADMIN_EMAIL` / `ADMIN_PASSWORD` | свои | админ при seed |
| `YANDEX_MAPS_API_KEY` | опционально | JS API карт |

### 2.4. База и seed

PostgreSQL (если выбран):

```bash
apt install -y postgresql
sudo -u postgres createuser -P swaga
sudo -u postgres createdb -O swaga swaga
# пропишите DATABASE_URL в .env
```

Инициализация данных:

```bash
source .venv/bin/activate
cd /home/swaga/kurscach/fashion-store/backend
python seed.py
```

Проверка вручную:

```bash
gunicorn -b 127.0.0.1:5000 -w 2 run:app
# в браузере временно через ssh -L 5000:127.0.0.1:5000 …
```

### 2.5. Systemd-служба Gunicorn

Файл `/etc/systemd/system/swaga.service`:

```ini
[Unit]
Description=Swaga Flask (Gunicorn)
After=network.target

[Service]
User=swaga
Group=swaga
WorkingDirectory=/home/swaga/kurscach/fashion-store/backend
EnvironmentFile=/home/swaga/kurscach/fashion-store/backend/.env
ExecStart=/home/swaga/kurscach/fashion-store/backend/.venv/bin/gunicorn -b 127.0.0.1:5000 -w 2 run:app
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
systemctl daemon-reload
systemctl enable --now swaga
systemctl status swaga
```

### 2.6. Nginx

Файл `/etc/nginx/sites-available/swaga`:

```nginx
server {
    listen 80;
    server_name swaga.example.ru;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

```bash
ln -s /etc/nginx/sites-available/swaga /etc/nginx/sites-enabled/
nginx -t && systemctl reload nginx
```

### 2.7. HTTPS (Let's Encrypt)

```bash
certbot --nginx -d swaga.example.ru
```

Certbot сам допишет SSL в конфиг Nginx. Обновите `BACKEND_URL` / `FRONTEND_URL` на `https://…` и перезапустите службу:

```bash
systemctl restart swaga
```

### 2.8. Webhook ЮKassa

В кабинете ЮKassa укажите:

`POST https://swaga.example.ru/api/payments/webhook`

Return URL: `https://swaga.example.ru/checkout/success`

### 2.9. Чек-лист после выкладки

- [ ] Открывается главная и каталог  
- [ ] Вход demo / admin  
- [ ] Checkout + поиск ПВЗ  
- [ ] Оплата (mock или боевая)  
- [ ] `/admin` только у администратора  
- [ ] HTTPS без предупреждений  

---

## 3. Вариант B. Render / Railway (без своего Nginx)

1. New Web Service → подключить GitHub `Batmanoff/kurscach`.
2. Root Directory: `fashion-store/backend` (или использовать корневой `Procfile`).
3. Build: `pip install -r requirements.txt`.
4. Start: `gunicorn -b 0.0.0.0:$PORT -w 2 run:app`.
5. Добавить Postgres addon → переменная `DATABASE_URL`  
   (для SQLAlchemy часто нужно `postgresql+psycopg://…`).
6. Задать `SECRET_KEY`, `BACKEND_URL`, `FRONTEND_URL` (= URL сервиса).
7. One-off / Shell: `python seed.py`.
8. HTTPS даёт платформа. Webhook ЮKassa — на выданный URL.

`Procfile` в корне репозитория:

```
web: cd fashion-store/backend && gunicorn -b 0.0.0.0:${PORT:-5000} -w 2 run:app
```

---

## 4. Docker (кратко)

В репозитории есть docker-compose для backend + Postgres:

```bash
docker compose up --build
```

Проброс `:5000`, затем `python seed.py` внутри контейнера / отдельной командой.

---

## 5. Типичные ошибки

| Симптом | Что проверить |
|---|---|
| 502 Bad Gateway | `systemctl status swaga`, порт 5000, права на `.env` |
| Пустой каталог | не выполнен `seed.py` |
| Оплата не подтверждается | webhook URL, HTTPS, секреты ЮKassa |
| Карта ПВЗ пустая | seed-список по городу; опционально `YANDEX_MAPS_API_KEY` |
| Admin недоступен | вход под `ADMIN_EMAIL` после seed |

---

## 6. Связь с курсовой

Раздел **2.4. Развёртывание** пояснительной записки опирается на этот документ: VPS с Nginx + Gunicorn + systemd + HTTPS либо PaaS Render/Railway. Для защиты достаточно продемонстрировать либо локальный стенд, либо опубликованный URL по одному из сценариев выше.
