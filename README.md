# IT Terms AI — объяснение IT-терминов с оценкой качества

Учебная система на Python 3.12: FastAPI + локальная Qwen2.5 3B через Ollama + BM25/опциональный Qdrant + Supervisor/Validator/Critic/Editor + HITL + Celery/Redis + Streamlit.

> **Статус:** Step 1–2 протестированы пользователем ранее (42 теста). Step 3–12 подготовлены как AI-assisted реализация; они требуют запуска и проверки в целевом Windows-окружении. README не утверждает, что полный Docker-стек уже проверен на ноутбуке.

## Быстрый запуск на ноутбуке с 8 ГБ RAM

1. Python 3.12, Poetry, Ollama с `qwen2.5:3b` уже установлены в предыдущих этапах.
2. `Copy-Item .env.example .env` (если `.env` ещё нет). В существующем проекте **не перезаписывать** настоящий `.env`. Задайте случайный `JWT_SECRET_KEY` (не коммитить).
3. `python -m poetry install` (в существующем Poetry-проекте нужные зависимости уже установлены). Если какой-то новый пакет отсутствует, сверить с `requirements-api.txt`.
4. `python -m poetry run python -m scripts.seed_db` — импорт 95 черновых IT-терминов в SQLite.
5. `ollama list` — проверьте модель `qwen2.5:3b`.
6. `python -m poetry run python run.py` — FastAPI на http://127.0.0.1:8000/docs
7. `python -m poetry run pytest tests/ -v` — тесты (зависимости должны быть установлены).
8. `python -m poetry add --group ui streamlit`, затем `python -m poetry run streamlit run streamlit_app/app.py` — веб-интерфейс на http://127.0.0.1:8501.

Для **первой демонстрации** оставьте `RAG_USE_VECTORS=false`, `HEALTH_REQUIRE_ALL=false` и `ENABLE_WORKER=false`. Это не означает, что Qdrant/Redis работают: `/health` показывает их фактическое состояние.

## API

- `GET /`, `/healthz`, `/health`, `/languages` — состояние и конфигурация.
- `POST /auth/register`, `/auth/login`, `GET /auth/me` — авторизация JWT.
- `GET /terms`, `/terms/{slug}`, редакторские `POST /terms`, `PUT /terms/{slug}` — база знаний.
- `POST /explain` с `{"term":"Docker","mode":"baseline|rag|full"}` — объяснения.
- `POST /explain/batch` — до пяти терминов.
- `GET /debug/retrieval?q=контейнеры` — показать найденные источники.
- `GET /hitl/pending`, `/hitl/stats`, `POST /hitl/{id}/confirm`, `/hitl/{id}/reject` — очередь ручной проверки (только editor/admin).
- `POST /admin/import/terms` — импорт CSV (editor/admin).

Роль editor назначается **вручную** (не через публичный API): `python -m poetry run python -m scripts.promote_editor student@example.com` после регистрации.

## Архитектура (адаптация переводческого RUNG)

`Streamlit -> FastAPI -> pipeline -> BM25 / Qdrant -> Ollama -> Validator -> Critic -> Editor -> Supervisor -> HITL -> (optional) Celery reindex`

- **Step 3:** SQLAlchemy, пять таблиц: users/terms/generations/reviews/generation_cache.
- **Step 4:** JWT, bcrypt и роли viewer/editor.
- **Step 5:** агенты, правила качества, rollback; точные промпты — `backend/agents/prompts.py`.
- **Step 6:** 95 учебных терминов в `data/import/terms.json`; 50 вопросов в `data/benchmark/questions.json`.
- **Step 7:** BM25 и опциональные multilingual embeddings + Qdrant + RRF.
- **Step 8:** реальные вызовы Ollama; Hugging Face — опциональный тяжёлый fallback.
- **Step 9:** три режима API baseline/rag/full и диагностические данные.
- **Step 10:** HITL — атомарное сохранение исправлений в БД.
- **Step 11:** Celery + Redis и переиндексация в фоне по явному включению.
- **Step 12:** восемь страниц Streamlit, Nginx, сравнение ответов и бенчмарк.

## Проверяем качество, а не имитируем его

`python -m poetry run python -m scripts.evaluate_benchmark --mode baseline --limit 5 --output data/benchmark/baseline.csv`

Запустите отдельно `rag` и `full` на одинаковых вопросах. Результаты содержат реальные ответы, задержки, пропуски, ошибки, ограниченную `keyword_recall` и (при наличии) оценку Critic. Они **не являются доказательством фактической правильности** без ручной разметки по шаблону `data/benchmark/human_review_template.csv`. Если Critic недоступен, score=`null`, а не выдуманная оценка.

## Docker

Из папки проекта: `docker compose -f infrastructure/docker-compose.yml up -d --build db app` (PostgreSQL и API). Начинайте с 2 сервисов, не запускайте полный стек на 8 ГБ.

Дополнительные профили: `--profile rag` (Qdrant), `--profile jobs` (Redis/Celery/Beat), `--profile proxy` (Nginx на :8080), `--profile ai` (отдельный Ollama, много памяти!). Qdrant требует предварительного индекса: `python -m poetry run python -m scripts.build_vector_index`, затем `RAG_USE_VECTORS=true` и перезапуск API. **Модель эмбеддингов не входит в облегчённый Docker-образ**, поэтому для векторного режима используйте Python/Poetry на хосте или создайте расширенный ML-образ. `OLLAMA_HOST` в Docker по умолчанию `host.docker.internal` (Ollama на Windows-хосте).

## Ограничения и безопасность

Это учебный прототип, не production-ready сервис: нет публичного HTTPS, лимитов запросов, миграций Alembic, полноценного механизма оценки истинности, системного мониторинга и проверенной сборки всех 9 сервисов. Стандартная локальная настройка CORS/DEBUG предназначена только для разработки. Не загружайте секреты и персональные данные в `.env.example` или логи. Ответы LLM могут быть ошибочными; Critic тоже может ошибаться. Данные учебные черновые, требуют фактчекинга. Реальные результаты измерений не включены заранее.

## Происхождение и вклад

Реализация Step 3–12 подготовлена при существенном содействии AI; пользователь самостоятельно проверяет, запускает, адаптирует и защищает проект. Существующие Step 1–2 и первоначальная история Git должны быть сохранены. Не изменяйте даты коммитов задним числом.

См. `docs/DELIVERY.md` для безопасного применения к существующему Git-репозиторию.
