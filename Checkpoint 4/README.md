# Сервис экспериментов: монотонность риска ridge-регрессии

> FastAPI-сервис годового проекта. Хранит и запускает численные эксперименты о том, как меняется риск при увеличении размера обучающей выборки.

## Что делает сервис

Сервис работает с той же моделью данных, что и в [Checkpoint 2](../Checkpoint%202/EDA.ipynb) и [Checkpoint 3](../Checkpoint%203.ipynb):

**x ~ N(0, Σ), y = xᵀθ\* + ξ, ξ ~ N(0, σ²).**

Эксперимент задаёт метод, размерность, число обусловленности Σ, уровень шума и список размеров выборки. Для каждого размера выборки сервис считает **избыточный риск** E(f(x) − xᵀθ\*)² = test MSE − σ², его стандартную ошибку и выбранную регуляризацию. Это та же ключевая метрика, что в Checkpoint 3.

При seed = 42 и числе обусловленности 100 или 10 000 модель в точности совпадает с моделью из ноутбуков: те же Σ и θ\*. Сетка λ, число повторов и подбор k для KNN взяты из кривой обучения Checkpoint 3.

| Метод | Название в Checkpoint 3 | Описание |
| --- | --- | --- |
| `ols` | Linear regression | Линейная регрессия без свободного члена |
| `ridge_cv` | Ridge (CV lambda) | Ridge, λ выбирается кросс-валидацией (leave-one-out) по сетке из 61 значения |
| `ridge_oracle` | Ridge (oracle lambda) | Ridge с λ, минимизирующим средний истинный риск: оценка из теоремы |
| `knn` | KNN (CV k) | k ближайших соседей, k выбирается 5-fold CV |

При первом запуске сервис сам считает 8 экспериментов (4 метода, число обусловленности 100 и 10 000, 200 повторов). Это занимает около полутора минут, после этого API готов.

## Маршруты

| Метод | Маршрут | Доступ | Описание |
| --- | --- | --- | --- |
| GET | `/info` | все | Назначение сервиса, данные, метрика и методы |
| GET | `/health` | все | Проверка готовности, включая базу данных |
| POST | `/auth/token` | все | Получить JWT по логину и паролю |
| GET | `/experiments` | все | Список экспериментов; фильтры `method`, `status`; пагинация `limit`, `offset` |
| GET | `/experiments/{id}` | все | Параметры эксперимента и версия датасета |
| GET | `/experiments/{id}/metrics` | все | Риск, стандартная ошибка и λ для каждого размера выборки; флаг `monotone` |
| GET | `/models/compare` | все | Сравнение методов при заданных размере выборки, размерности и обусловленности |
| POST | `/forward` | все | Предсказание модели эксперимента в точке `x` и истинное значение xᵀθ\* |
| POST | `/experiments` | JWT admin | Запустить новый эксперимент и сохранить метрики |
| DELETE | `/experiments/{id}` | JWT admin | Удалить эксперимент вместе с метриками |

Коды ответов: `200`, `201` (создано), `204` (удалено), `400` (неверное число признаков в `/forward`), `401` (нет токена или он неверный), `403` (токен пользователя без прав admin), `404` (не найдено), `422` (ошибка валидации).

Пользователей двое, оба задаются в `.env`: **admin** может запускать и удалять эксперименты, **viewer** может только читать.

## Запуск в Docker

```bash
cd "Checkpoint 4"
cp .env.example .env          # поменять пароли и JWT_SECRET
docker compose up --build
```

API: http://localhost:8000, документация: http://localhost:8000/docs. Миграции применяются автоматически (`alembic upgrade head`) перед запуском сервера.

Чтобы вызвать защищённые маршруты в `/docs`: выполнить `POST /auth/token`, скопировать `access_token`, нажать **Authorize** и вставить токен.

## Примеры запросов

```bash
# описание сервиса
curl http://localhost:8000/info

# завершённые эксперименты с Ridge (CV lambda)
curl "http://localhost:8000/experiments?method=ridge_cv&status=finished&limit=10"

# кривая обучения эксперимента 3, Ridge (oracle lambda)
curl http://localhost:8000/experiments/3/metrics

# сравнение методов при n = 100 и обусловленности 10 000
curl "http://localhost:8000/models/compare?sample_size=100&condition_number=10000"

# предсказание модели эксперимента 2 в точке
curl -X POST http://localhost:8000/forward \
  -H "Content-Type: application/json" \
  -d '{"experiment_id": 2, "x": [-0.1, 0.34, -0.09]}'

# токен и запуск нового эксперимента
TOKEN=$(curl -s -X POST http://localhost:8000/auth/token \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "<ADMIN_PASSWORD из .env>"}' \
  | python3 -c "import sys, json; print(json.load(sys.stdin)['access_token'])")

curl -X POST http://localhost:8000/experiments \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name": "Ridge (CV lambda), d=5", "method": "ridge_cv", "dim": 5, "condition_number": 1000}'

# удаление эксперимента 9
curl -X DELETE http://localhost:8000/experiments/9 -H "Authorization: Bearer $TOKEN"
```

## Запуск без Docker

```bash
cd "Checkpoint 4"
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env
# для локальной SQLite в .env указать DATABASE_URL=sqlite:///./experiments.db
alembic upgrade head
uvicorn app.main:app --reload
```

## Проверки

```bash
ruff check . && ruff format --check .
mypy app tests
pytest
```

Тесты используют SQLite в памяти и проверяют `GET /info`, ошибки валидации `422`, защиту JWT `401` и `403`, `404`, пагинацию и основной сценарий: запуск эксперимента, метрики, сравнение, предсказание, удаление.

Workflow `.github/workflows/service.yml` запускается на GitHub при каждом push и Pull Request: ruff, mypy и pytest, затем сборка контейнеров `docker compose up --build`, ожидание `/health`, примеры запросов и проверка, что контейнер работает от непривилегированного пользователя `appuser`.

## Структура

| Путь | Содержание |
| --- | --- |
| `app/main.py` | Приложение FastAPI, маршруты, начальные эксперименты |
| `app/config.py` | Настройки из переменных окружения (`.env`) |
| `app/db.py` | Подключение SQLAlchemy и сессия БД (`get_db`) |
| `app/models.py` | Таблицы ORM: `experiments`, `metrics` |
| `app/schemas.py` | Схемы Pydantic v2 для запросов и ответов |
| `app/security.py` | Проверка пароля и создание JWT |
| `app/deps.py` | Зависимости `Depends`: сессия БД, текущий пользователь, проверка прав admin |
| `app/routers/` | Маршруты: info, auth, experiments, models |
| `app/services/simulation.py` | Модель данных и методы из Checkpoint 3, без работы с БД |
| `app/services/experiments.py` | Бизнес-логика: запуск, список, сравнение, предсказание, удаление |
| `app/services/seed.py` | Начальные эксперименты для пустой базы |
| `alembic/` | Миграции схемы БД |
| `tests/` | Тесты pytest и TestClient |
