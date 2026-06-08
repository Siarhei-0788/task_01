import os
import signal
import sys
import logging
import threading
from urllib.parse import urlsplit, urlunsplit, quote
from datetime import datetime, timezone
from flask import Flask, jsonify, request

# Константы ENV
ENV_STU_ID = os.getenv("STU_ID", "230489")
ENV_STU_GROUP = os.getenv("STU_GROUP", "АС-576")
ENV_STU_VARIANT = os.getenv("STU_VARIANT", "14")

PORT = int(os.getenv("APP_PORT", "9062"))
HOST = os.getenv("APP_HOST", "0.0.0.0")

app = Flask(__name__)

# Настройка логгера
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    stream=sys.stdout,
)
logger = logging.getLogger("app")

shutdown_requested = threading.Event()

# Счётчик визитов (в памяти, для теста)
visit_counter = 0


def _mask_db_url(url: str) -> str:
    """Вернуть URL базы данных с замаскированным паролем."""
    try:
        parts = urlsplit(url)
        if not parts.netloc:
            return url

        username = parts.username
        hostname = parts.hostname or ""
        port = parts.port

        userinfo = None
        if username is not None:
            userinfo = quote(username)
            if parts.password is not None:
                userinfo = f"{userinfo}:***"

        netloc_host = hostname
        if ":" in hostname and not hostname.startswith("["):
            netloc_host = f"[{hostname}]"

        hostport = f"{netloc_host}:{port}" if port is not None else netloc_host
        netloc = f"{userinfo}@{hostport}" if userinfo is not None else hostport

        return urlunsplit((parts.scheme, netloc, parts.path, parts.query, parts.fragment))
    except Exception:
        import re
        return re.sub(r":([^:@/]+)@", r":***@", url)


def log_startup_metadata():
    logger.info("==== Application Startup ====")
    logger.info("Student ID: %s", ENV_STU_ID)
    logger.info("Student Group: %s", ENV_STU_GROUP)
    logger.info("Student Variant: %s", ENV_STU_VARIANT)
    db_url = os.getenv("DATABASE_URL")
    if db_url:
        safe_url = _mask_db_url(db_url)
        logger.info("DATABASE_URL: %s", safe_url)
    for k, v in os.environ.items():
        if k.startswith("STU_"):
            logger.info("ENV %s=%s", k, v)
    logger.info("================================")


@app.route("/healthz", methods=["GET"])
def healthz():
    return jsonify({"status": "ok", "timestamp": datetime.now(timezone.utc).isoformat()}), 200


@app.route("/ready", methods=["GET"])
def ready():
    """Readiness probe - проверяет, готов ли сервис принимать трафик"""
    # В данном случае всегда готов, так как нет зависимостей
    return jsonify({"status": "ready", "timestamp": datetime.now(timezone.utc).isoformat()}), 200


@app.route("/")
def index():
    return jsonify(
        {
            "message": "Flask service for containerization lab (variant 14)",
            "student": {
                "id": ENV_STU_ID,
                "group": ENV_STU_GROUP,
                "variant": ENV_STU_VARIANT,
            },
            "endpoints": {
                "health": "/healthz",
                "ready": "/ready",
                "visit": "/visit",
                "echo": "/echo (POST)"
            }
        }
    )


@app.route("/visit", methods=["GET"])
def visit():
    """Эндпоинт для подсчёта визитов (лабораторная работа)"""
    global visit_counter
    try:
        visit_counter += 1
        
        logger.info("Visit #%d from student %s, variant %s", 
                   visit_counter, ENV_STU_ID, ENV_STU_VARIANT)
        
        return jsonify({
            "visits": visit_counter,
            "student_id": ENV_STU_ID,
            "group": ENV_STU_GROUP,
            "variant": ENV_STU_VARIANT,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }), 200
    except Exception as e:
        logger.error(f"Error in visit endpoint: {e}")
        return jsonify({"error": "Internal server error"}), 500


@app.route("/echo", methods=["POST"])
def echo():
    data = request.get_json(silent=True) or {}
    return jsonify({"echo": data, "received_at": datetime.now(timezone.utc).isoformat()})


def initiate_graceful_shutdown(signum: int, _frame):
    """Обработчик сигнала для корректного завершения работы."""
    logger.warning("Received signal %s - initiating graceful shutdown...", signum)
    if not shutdown_requested.is_set():
        logger.info("Stop accepting new connections. Shutdown flag set.")
    shutdown_requested.set()


SERVER_TIMEOUT = 1

def run_server():
    log_startup_metadata()
    logger.info("Starting Flask server on %s:%d", HOST, PORT)
    from werkzeug.serving import make_server

    http_server = make_server(HOST, PORT, app)
    http_server.timeout = SERVER_TIMEOUT

    try:
        while not shutdown_requested.is_set():
            http_server.handle_request()
    except KeyboardInterrupt:
        logger.warning("KeyboardInterrupt caught. Shutting down...")
        shutdown_requested.set()

    logger.info("Graceful shutdown complete.")


def main():
    signal.signal(signal.SIGTERM, initiate_graceful_shutdown)
    signal.signal(signal.SIGINT, initiate_graceful_shutdown)
    run_server()


if __name__ == "__main__":
    main()