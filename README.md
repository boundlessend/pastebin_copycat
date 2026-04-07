# pastebin copycat

## что умеет

- создать текстовый сниппет;
- получить сниппет по `id`;
- получить raw-версию сниппета;
- получить список публичных сниппетов;
- удалить сниппет.

## что внутри

- Python
- FastAPI
- Pydantic
- uvicorn
- PostgreSQL
- Alembic
- SQLAlchemy
- pytest

## структура проекта

```text
.
├── alembic/
├── app/
├── docs/
├── tests/
├── .dockerignore
├── .env.example
├── alembic.ini
├── docker-compose.yml
├── Dockerfile
├── Makefile
├── README.md
└── requirements.txt
```

## переменные окружения

Пример файла `.env`:

```env
DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/pastebin
MAX_CONTENT_LENGTH=10000
```

### описание переменных

- `DATABASE_URL` — строка подключения к PostgreSQL
- `MAX_CONTENT_LENGTH` — максимальный размер контента сниппета в символах

## запуск через Docker Compose

### 1. собрать образы и поднять PostgreSQL

```bash
docker compose up -d postgres
```

### 2. применить миграции внутри контейнера приложения

```bash
docker compose run --rm app alembic upgrade head
```

### 3. поднять приложение

```bash
docker compose up --build -d app
```

### как проверить, что контейнеры запущены

```bash
docker compose ps
```

### как посмотреть логи приложения

```bash
docker compose logs -f app
```

после запуска API будет доступно по адресу:

```text
http://127.0.0.1:8000
```

Swagger UI:

```text
http://127.0.0.1:8000/docs
```

### как остановить контейнеры

```bash
docker compose down
```

### как остановить контейнеры и удалить volume базы

```bash
docker compose down -v
```

## команды Makefile

установить зависимости:

```bash
make install
```

поднять только PostgreSQL:

```bash
make up-db
```

остановить контейнеры:

```bash
make down-db
```

применить миграции локально:

```bash
make migrate
```

запустить сервис локально:

```bash
make run
```

запустить тесты:

```bash
make test
```

проверить синтаксис и тесты:

```bash
make check
```

поднять всё через Docker:

```bash
make docker-up
```

применить миграции в Docker:

```bash
make docker-migrate
```

посмотреть логи приложения в Docker:

```bash
make docker-logs
```

остановить Docker-контейнеры:

```bash
make docker-down
```

## API

### создать сниппет

```http
POST /snippets
Content-Type: application/json
```

пример тела запроса:

```json
{
  "content": "print('hello')",
  "title": "пример",
  "language": "python",
  "is_public": true,
  "expires_in_seconds": 3600
}
```

пример успешного ответа:

```json
{
  "id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
  "content": "print('hello')",
  "title": "пример",
  "language": "python",
  "is_public": true,
  "created_at": "2026-04-02T12:00:00Z",
  "expires_at": "2026-04-02T13:00:00Z"
}
```

### получить сниппет по id

```http
GET /snippets/{snippet_id}
```

возвращает содержимое и метаданные сниппета.

### получить raw-версию сниппета

```http
GET /snippets/{snippet_id}/raw
```

возвращает только текстовое содержимое сниппета.

### получить список публичных сниппетов

```http
GET /snippets/public
GET /snippets/public?language=python
```

в список попадают только публичные и неистекшие сниппеты
список отсортирован по `created_at` по убыванию: сначала новые

### удалить сниппет

```http
DELETE /snippets/{snippet_id}
```

успешный ответ:

```http
204 No Content
```

## формат ошибок

все ошибки возвращаются в едином формате:

```json
{
  "error": {
    "code": "validation_error",
    "message": "некорректные данные запроса",
    "details": [
      {
        "field": "content",
        "message": "контент не должен быть пустым"
      }
    ]
  }
}
```

### основные коды ошибок

- `validation_error` — ошибка валидации запроса
- `snippet_not_found` — сниппет не найден
- `snippet_expired` — срок жизни сниппета истек

## выбранные правила для `is_public` и expiration

### `is_public`

- по умолчанию `false`
- если `true`, сниппет попадает в публичный список
- если `false`, сниппет не попадает в публичный список, но доступен по прямому `id`

### expiration

- если `expires_in_seconds` не передан, сниппет не истекает
- если `expires_in_seconds` передан, при создании вычисляется `expires_at`
- истекший сниппет нельзя получить ни через обычную ручку, ни через raw
- истекший сниппет не попадает в список публичных сниппетов
- при обращении к истекшему сниппету сервис возвращает `410 Gone`

## тесты

запуск тестов:

```bash
pytest -q
```

или

```bash
make test
```

## сценарии ручной проверки

### 1. создание публичного сниппета

```bash
curl -X POST http://127.0.0.1:8000/snippets \
  -H 'Content-Type: application/json' \
  -d '{
    "content": "print(123)",
    "title": "demo",
    "language": "python",
    "is_public": true,
    "expires_in_seconds": 3600
  }'
```

ожидание:
- статус `201`
- в ответе есть `id`, `created_at`, `expires_at`

### 2. чтение сниппета по id

```bash
curl http://127.0.0.1:8000/snippets/<SNIPPET_ID>
```

ожидание:
- статус `200`
- возвращаются `content` и метаданные

### 3. получение raw-версии

```bash
curl http://127.0.0.1:8000/snippets/<SNIPPET_ID>/raw
```

ожидание:
- статус `200`
- в теле только текст сниппета

### 4. получение списка публичных сниппетов

```bash
curl http://127.0.0.1:8000/snippets/public
```

ожидание:
- статус `200`
- в списке только публичные и неистекшие записи

### 5. фильтрация публичных сниппетов по языку

```bash
curl "http://127.0.0.1:8000/snippets/public?language=python"
```

ожидание:
- статус `200`
- в списке только записи с языком `python`

### 6. попытка создать пустой сниппет

```bash
curl -X POST http://127.0.0.1:8000/snippets \
  -H 'Content-Type: application/json' \
  -d '{
    "content": "   "
  }'
```

ожидание:
- статус `422`
- код ошибки `validation_error`
- сообщение про пустой контент

### 7. попытка получить несуществующий сниппет

```bash
curl http://127.0.0.1:8000/snippets/3fa85f64-5717-4562-b3fc-2c963f66afa6
```

ожидание:
- статус `404`
- код ошибки `snippet_not_found`

### 8. удаление сниппета

```bash
curl -X DELETE http://127.0.0.1:8000/snippets/<SNIPPET_ID>
```

ожидание:
- статус `204`

повторная попытка получить этот сниппет:

```bash
curl http://127.0.0.1:8000/snippets/<SNIPPET_ID>
```

ожидание:
- статус `404`