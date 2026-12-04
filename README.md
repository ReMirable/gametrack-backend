# GameTrack API

![Tests](https://github.com/ReMirable/gametrack-backend/actions/workflows/tests.yml/badge.svg)
![Docker](https://github.com/ReMirable/gametrack-backend/actions/workflows/publish-docker.yml/badge.svg)
![Documentation](https://github.com/ReMirable/gametrack-backend/actions/workflows/publish-docs.yml/badge.svg)

Серверное приложение для управления коллекцией видеоигр
и отслеживания прогресса их прохождения.

Лабораторная работа №6 — разработка серверного приложения с CI/CD.

## Возможности

- Добавление, редактирование и удаление игр.
- Отслеживание прогресса прохождения.
- Автоматическое изменение статуса игры.
- Выставление личных оценок.
- Поиск по названию.
- Фильтрация по жанру, платформе и статусу.
- Расчёт статистики коллекции.
- Постоянное хранение данных в SQLite.

## Технологии

- Python 3.13
- FastAPI
- Pydantic
- SQLite
- Pytest
- Docker
- GitHub Actions
- GitHub Pages
- GitHub Container Registry
- OpenAPI и Swagger UI

## Документация

https://remirable.github.io/gametrack-backend/

## Запуск через Docker

```bash
docker pull ghcr.io/remirable/gametrack-backend:latest
```

```bash
docker run -d --name gametrack-server -p 127.0.0.1:8001:8000 -v gametrack-data:/app/data ghcr.io/remirable/gametrack-backend:latest
```

После запуска:

- API: http://127.0.0.1:8001
- Swagger UI: http://127.0.0.1:8001/docs
- Health Check: http://127.0.0.1:8001/api/health

Для остановки контейнера:

```bash
docker stop gametrack-server
docker rm gametrack-server
```

Данные сохраняются в Docker volume `gametrack-data`.

## Локальный запуск на Windows

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --port 8001
```

## REST API

| Метод | Эндпоинт | Описание |
|---|---|---|
| GET | /api/health | Проверка доступности |
| GET | /api/games | Список игр, поиск и фильтрация |
| POST | /api/games | Добавление игры |
| GET | /api/games/{id} | Получение игры |
| PATCH | /api/games/{id} | Редактирование игры |
| DELETE | /api/games/{id} | Удаление игры |
| GET | /api/stats | Статистика коллекции |

## Тестирование

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -v
```

Реализовано 53 автоматических теста, покрывающих
REST API, валидацию, бизнес-логику,
хранение данных и расчёт статистики.

## CI/CD

GitHub Actions обеспечивает:

- Автоматический запуск тестов при Pull Request.
- Запуск тестов при изменении основной ветки.
- Генерацию и публикацию OpenAPI в GitHub Pages.
- Сборку и публикацию Docker-образа в GHCR.

## Разработка

При разработке приложения использовалась публичная
большая языковая модель ChatGPT.

## Бизнес-логика приложения

- Запланированная игра имеет прогресс 0%.
- Пройденная игра имеет прогресс 100%.
- При достижении 100% статус автоматически меняется на completed.
- Прогресс ограничен диапазоном от 0 до 100%.
- Личная оценка ограничена диапазоном от 1 до 10.
- Средняя оценка рассчитывается только по оценённым играм.
- Некорректные данные отклоняются с HTTP 422.
- Несуществующие игры возвращают HTTP 404.