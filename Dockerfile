# ---- Builder stage ----
FROM python:3.11-alpine AS builder

WORKDIR /app

# Копируем requirements.txt из папки src
COPY src/requirements.txt ./

# Устанавливаем зависимости
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# ---- Final stage ----
FROM python:3.11-alpine

LABEL org.bstu.student.fullname="Пачко Сергей Александрович"
LABEL org.bstu.student.id="230489"
LABEL org.bstu.group="АС-576"
LABEL org.bstu.variant="14"
LABEL org.bstu.course="RSIOT"

ENV STU_ID=230489 \
    STU_GROUP=АС-576 \
    STU_VARIANT=14 \
    APP_PORT=9062 \
    APP_HOST=0.0.0.0

RUN adduser -D -u 10001 appuser

WORKDIR /app

# Копируем зависимости из builder
COPY --from=builder /install /usr/local

# Копируем исходный код из папки src
COPY src/ .

RUN apk add --no-cache wget

EXPOSE 9062

HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD wget --no-hsts -qO- http://127.0.0.1:9062/healthz || exit 1

USER 10001

ENTRYPOINT ["python", "app.py"]