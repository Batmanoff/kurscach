import os
from datetime import timedelta
from urllib.parse import quote

from flask import Flask, jsonify, redirect, request, url_for
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy

from app.config import Config

db = SQLAlchemy()
migrate = Migrate()
jwt = JWTManager()


def _rate_limit_defaults() -> list[str]:
    """Build Limiter defaults.

    Old hard-coded ``200 per hour`` made Locust (same IP) return 429 on the whole
    site for up to an hour. Dev/local uses a high per-minute cap so load bats
    do not look like a dead server; production keeps Config / env defaults.
    """
    if os.getenv("RATELIMIT_DISABLED") == "1":
        return []
    explicit = (os.getenv("RATELIMIT_DEFAULT") or "").strip()
    if explicit:
        return [explicit]
    if os.getenv("FLASK_ENV") == "development":
        return ["2000 per minute"]
    return ["120 per minute"]


limiter = Limiter(
    key_func=get_remote_address,
    default_limits=_rate_limit_defaults(),
    storage_uri="memory://",
)


def create_app(config_object: type[Config] | None = None) -> Flask:
    app = Flask(__name__, static_folder="static", template_folder="templates")
    cfg = config_object or Config
    app.config.from_object(cfg)
    app.config.setdefault("STORE_NAME", "Swaga")
    app.config.setdefault("PERMANENT_SESSION_LIFETIME", timedelta(days=14))

    # Trust Render / other reverse proxies for HTTPS redirects and secure cookies.
    if os.getenv("RENDER") or os.getenv("RENDER_EXTERNAL_URL"):
        from werkzeug.middleware.proxy_fix import ProxyFix

        app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)
        app.config["SESSION_COOKIE_SECURE"] = True
        app.config["REMEMBER_COOKIE_SECURE"] = True

    storage_uri = getattr(cfg, "RATELIMIT_STORAGE_URI", None) or "memory://"
    if not str(storage_uri).startswith(("memory://", "redis://", "rediss://")):
        storage_uri = "memory://"
    app.config["RATELIMIT_STORAGE_URI"] = storage_uri

    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    CORS(app, resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}}, supports_credentials=True)
    limiter.init_app(app)
    try:
        limiter._storage_uri = storage_uri
        from limits import parse_storage_uri as _parse

        limiter._storage = _parse(storage_uri)
    except Exception:
        limiter._storage_uri = "memory://"

    app.jinja_env.filters["urlencode"] = lambda u: quote(str(u), safe="")

    from app import models  # noqa: F401
    from app.routes import register_blueprints
    from app.utils.schema import ensure_order_delivery_columns

    register_blueprints(app)

    with app.app_context():
        try:
            db.create_all()
            ensure_order_delivery_columns()
        except Exception:
            # Don't block boot if DB not ready yet
            pass

    @app.get("/api/health")
    @limiter.exempt
    def health():
        return jsonify(
            {
                "status": "ok",
                "payments": "yookassa" if Config().yookassa_enabled else "mock",
                "currency": "RUB",
                "ui": "flask-jinja",
            }
        )

    def _wants_json() -> bool:
        return request.path.startswith("/api/") or "application/json" in (
            request.accept_mimetypes.best or ""
        )

    @app.errorhandler(400)
    def bad_request(err):
        if _wants_json():
            return jsonify({"error": getattr(err, "description", "bad_request")}), 400
        return redirect(request.referrer or url_for("web.home"))

    @app.errorhandler(401)
    def unauthorized(err):
        if _wants_json():
            return jsonify({"error": "unauthorized"}), 401
        return redirect(url_for("web.login"))

    @app.errorhandler(403)
    def forbidden(err):
        if _wants_json():
            return jsonify({"error": "forbidden"}), 403
        return redirect(url_for("web.home"))

    @app.errorhandler(404)
    def not_found(err):
        if _wants_json():
            return jsonify({"error": "not_found"}), 404
        return (
            "<!doctype html><html><body style='font-family:sans-serif;padding:3rem'>"
            "<h1>404</h1><p>Страница не найдена. <a href='/'>На главную</a></p></body></html>",
            404,
        )

    @app.errorhandler(429)
    def rate_limited(err):
        if _wants_json():
            return jsonify({"error": "rate_limited", "message": str(err.description)}), 429
        return "Слишком много запросов. Подождите минуту.", 429

    @app.errorhandler(500)
    def server_error(err):
        if _wants_json():
            return jsonify({"error": "server_error"}), 500
        return "Ошибка сервера", 500

    return app
