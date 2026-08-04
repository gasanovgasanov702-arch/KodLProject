# MedVision AI

AI-платформа для определения лекарств по фотографии упаковки, блистера, таблетки или флакона с полной справочной информацией из официальных баз данных.

## Возможности

- **Распознавание по фото** — OCR (EasyOCR + Tesseract) + CLIP + AI matching
- **Проверка качества фото** — подсказки для улучшения снимка
- **Полная карточка препарата** — МНН, производитель, ATC, NDC, RxNorm, инструкция
- **Умный поиск** — по названию, МНН, NDC, RxNorm, ATC, штрихкоду (< 300 мс)
- **Поиск по заболеванию** — «Грипп», «Боль» и др.
- **Взаимодействия** — анализ нескольких препаратов
- **Сравнение** — таблица двух препаратов
- **История и избранное** — личный кабинет
- **ИИ рекомендация** — понятное объяснение с disclaimer

## Источники данных (только бесплатные)

| Источник | Данные |
|----------|--------|
| [DailyMed](https://dailymed.nlm.nih.gov/) | SPL XML — инструкции, показания |
| [RxNorm](https://www.nlm.nih.gov/research/umls/rxnorm/) | Идентификаторы, связи |
| [openFDA](https://open.fda.gov/) | NDC, labels, enrichment |

## Стек

**Frontend:** Next.js 15, React 19, TailwindCSS, Framer Motion, next-themes

**Backend:** FastAPI, PostgreSQL + pgvector, Redis, Celery

**ML:** OpenCV, EasyOCR, Tesseract, CLIP (HuggingFace), YOLO/Florence (detection)

## Быстрый старт

### 1. Клонирование и настройка

```bash
cp .env.example .env
```

### 2. Docker Compose

```bash
docker compose up -d --build
```

Сервисы:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- Swagger: http://localhost:8000/docs

### 3. Загрузка данных (ETL)

```bash
docker compose exec backend python -m app.etl.run --sources dailymed,rxnorm,openfda
```

Или через API:

```bash
curl -X POST http://localhost:8000/api/v1/etl/trigger
```

## Локальная разработка

### Backend

```bash
cd backend
pip install -e ".[dev]"
uvicorn app.main:app --reload
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

### Миграции

```bash
cd backend
alembic upgrade head
```

### Тесты

```bash
cd backend
pytest -v
```

## API Endpoints

| Method | Path | Описание |
|--------|------|----------|
| POST | `/api/v1/identify` | Распознавание по фото |
| GET | `/api/v1/search?q=` | Умный поиск |
| GET | `/api/v1/search/disease/{name}` | Поиск по болезни |
| GET | `/api/v1/drugs/{id}` | Карточка препарата |
| GET | `/api/v1/drugs/{id}/analogs` | Аналоги |
| POST | `/api/v1/drugs/compare` | Сравнение |
| POST | `/api/v1/interactions/check` | Взаимодействия |
| GET | `/api/v1/user/history` | История |
| POST | `/api/v1/etl/trigger` | Запуск ETL |

## Структура проекта

```
medvision-ai/
├── frontend/          # Next.js приложение
├── backend/           # FastAPI + ML + ETL
│   ├── app/
│   │   ├── api/v1/    # REST endpoints
│   │   ├── ml/        # Vision pipeline
│   │   ├── etl/       # DailyMed, RxNorm, openFDA
│   │   ├── models/    # SQLAlchemy models
│   │   └── services/  # Business logic
│   ├── alembic/       # DB migrations
│   └── tests/
├── infra/             # Nginx, PostgreSQL init
├── docker-compose.yml
└── .github/workflows/ # CI/CD
```

## Production

```bash
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

## Disclaimer

Информация носит справочный характер и не заменяет консультацию врача.

## Лицензия

MIT
