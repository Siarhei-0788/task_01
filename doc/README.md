# Лабораторная работа №1 — Контейнеризация и Docker (Вариант 14)

## 1. Цель работы

Закрепить навыки контейнеризации приложений с использованием Docker: упаковка Flask-сервиса, настройка healthcheck, graceful shutdown, организация multi-stage сборки, работа с docker compose, использование переменных окружения и метаданных.

## 2. Шаги сборки и запуска

### Предварительно

Требуется установленный **Docker Desktop v4.45.0** (или совместимый движок) на **Windows 11 24H2**.

### Быстрый старт с Make (рекомендуемый способ)

```powershell
# Просмотр всех доступных команд
make help

# Сборка и запуск
make build
make up

# Проверка здоровья приложения
make health

# Просмотр логов
make logs

# Остановка приложения
make stop

# Полная остановка и удаление сервисов
make down
```

### Альтернативно через Docker команды

```powershell
# Сборка образа вручную с требуемым тегом варианта/студента
docker build -t Siarhei-0788/lab1-v14:stu-230489-v14 .

# Запуск через docker compose
docker compose up -d --build

# Просмотр логов приложения
docker compose logs -f app

# Остановка
docker compose down
```

## 3. Пример логов работы

```text
2026-06-08 14:27:14,895 | INFO | 127.0.0.1 - - [08/Jun/2026 14:27:14] "GET /healthz HTTP/1.1" 200 -
2026-06-08 14:27:27,827 | INFO | 172.18.0.1 - - [08/Jun/2026 14:27:27] "GET /ready HTTP/1.1" 200 -
2026-06-08 14:27:42,585 | INFO | Visit #1 from student 230489, variant 14
2026-06-08 14:27:42,586 | INFO | 172.18.0.1 - - [08/Jun/2026 14:27:42] "GET /visit HTTP/1.1" 200 -
2026-06-08 14:27:59,117 | INFO | Visit #2 from student 230489, variant 14
2026-06-08 14:27:59,119 | INFO | 172.18.0.1 - - [08/Jun/2026 14:27:59] "GET /visit HTTP/1.1" 200 -
2026-06-08 14:28:13,781 | INFO | 172.18.0.1 - - [08/Jun/2026 14:28:13] "GET / HTTP/1.1" 200 -
2026-06-08 14:28:44,539 | WARNING | Received signal 15 - initiating graceful shutdown...
2026-06-08 14:28:44,541 | INFO | Stop accepting new connections. Shutdown flag set.
2026-06-08 14:28:45,222 | INFO | Graceful shutdown complete.
```

## 4. Пример запроса к `/healthz`

```powershell
# С помощью Make (рекомендуемый способ)
make health

# Или вручную через PowerShell
Invoke-RestMethod -Uri http://localhost:9062/healthz -Method GET

# Или с помощью curl
curl http://localhost:9062/healthz
```

Пример ответа:

```json
{
  "status": "ok",
  "timestamp": "2026-06-08T14:27:14.895066+00:00"
}
```
## 5. Пример запроса к `/visit`

```powershell
# С помощью Make (рекомендуемый способ)
curl http://localhost:9062/visit

Пример ответа:

```json
{
  "group": "АС-576",
  "student_id": "230489",
  "timestamp": "2026-06-08T14:27:59.118315+00:00",
  "variant": "14",
  "visits": 2
}
```

## 6. Структура репозитория

```text
.
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
├── Makefile
├── README.md
└── src/
    ├── app.py
    └── requirements.txt
```

## 7. Описание компонентов

- Flask приложение (src/app.py): маршруты / (информация), /healthz (health check), /ready (readiness probe), /visit (счётчик визитов), /echo (POST echo). Логирует учебные ENV и корректно завершается по SIGTERM/SIGINT (graceful shutdown).
- Dockerfile: multi-stage (builder + final), Alpine, непривилегированный пользователь UID 10001, HEALTHCHECK, LABELS (учебные метаданные), pip без кэша.
- docker-compose.yml: сервисы db (Postgres 16 Alpine) и app; именование по шаблону (app-as576-230489-v14, db-as576-230489-v14, сеть net-as576-230489-v14, том data_w14), метки (labels) на обоих сервисах.

## 8. Метаданные студента

- **ФИО (полностью):** Пачко Сергей Александрович 
- **Группа:** АС-576
- **№ студенческого (StudentID):** 230489
- **Email (учебный):** <serg25@gmail.com>
- **GitHub username:** Siarhei-0788
- **Вариант №:** 14
- **Дата выполнения:** 08.06.2026
- **ОС (версия), версия Docker Desktop/Engine:** Windows 11 24H2, Docker Desktop v4.45.0

В артефактах:

- **Dockerfile → LABEL:**
  - org.bstu.student.fullname = Пачко Сергей Александрович
  - org.bstu.student.id = 230489
  - org.bstu.group = АС-576
  - org.bstu.variant = 14
  - org.bstu.course = RSIOT
- **docker-compose.yml → labels на сервисах:**
  - org.bstu.owner = Siarhei-0788
  - org.bstu.student.slug = as576-230489-v14
- **slug** = as576-230489-v14

## 9. Дополнительно
- Образ создаётся через multi-stage: зависимости устанавливаются отдельно и копируются в финальный слой для оптимизации размера (<150MB).
- Используется HEALTHCHECK, чтобы оркестратор мог отслеживать состояние контейнера.
- ENTRYPOINT в exec-форме обеспечивает доставку сигналов приложению (graceful shutdown).
- Логи пишутся в stdout для интеграции с Docker logging driver.

## 10. Команды для быстрого теста

### С помощью Make

```powershell
# Проверка состояния контейнеров
make ps

# Проверка размера образа
make image-size

# Тест graceful shutdown
make graceful-test

# Открыть shell в контейнере
make shell

# Очистка Docker ресурсов
make clean
```

### Прямые Docker команды

```powershell
# Проверка состояния контейнеров
docker ps

# Просмотр health статуса
docker inspect --format='{{json .State.Health}}' app-as576-230489-v14
#Проверка health endpoint
curl http://localhost:9062/healthz

# Проверка visit endpoint
curl http://localhost:9062/visit
curl http://localhost:9062/visit
# Отправка POST на /echo
curl -X POST http://localhost:9062/echo -H "Content-Type: application/json" -d '{"msg":"hello"}'
```
# Проверка graceful shutdown
docker kill --signal=SIGTERM app-as576-230489-v14
docker-compose logs app --tail=10

## 11. Имя проекта Docker Compose

Иногда при запуске `make up` в директории с пробелами или не-ASCII символами (например, кириллицей) Docker Compose может вывести ошибку:

```text
project name must not be empty
```

Чтобы избежать проблем с именем проекта из-за кириллицы в пути, все команды docker compose используют явное указание --project-name as576-230489-v14.


Проверить, что используется нужное имя:

```powershell
make ps
```

Причина: Docker пытается вычислить имя проекта из имени директории, но в редких случаях (особенно Windows + кириллица) это может вернуть некорректное значение. Явное указание имени делает процесс детерминированным.
