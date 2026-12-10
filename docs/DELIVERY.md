# Delivery / применение Step 3–12

Этот архив **не является клоном** закрытого/недоступного исходного Git-репозитория. Здесь есть `complete_project/` (самодостаточная реконструированная версия), `stage_changes/week-3..12` (новые и изменённые файлы), `apply_stages.py` (импорт в **твой настоящий** Git-репозиторий с сохранением исходных коммитов).

## Windows: безопасный импорт

1. Сделать резервную копию папки `C:\Users\sagie\Projects\it-terms-ai` или удостовериться, что всё отправлено в GitHub.
2. Проверить `git status` в этом репозитории: `On branch main`, `nothing to commit`.
3. Распаковать архив **в отдельную папку**, например `C:\Users\sagie\Downloads\it-terms-ai-delivery`.
4. Запустить сначала:

   `python apply_stages.py --repo "C:\Users\sagie\Projects\it-terms-ai" --dry-run`

5. Если проверки прошли, выполнить:

   `python apply_stages.py --repo "C:\Users\sagie\Projects\it-terms-ai"`

6. Скрипт создаст ветки `week-3` ... `week-12`, коммиты и merge-коммиты на основе твоего настоящего `main`. **Никакого автопуша и изменения дат коммитов.** Автором/коммиттером будет тот, кто указан в локальном Git (`git config user.name` и `git config user.email`).
7. Сверить настройки Poetry: `python -m poetry check`; затем `python -m poetry install`. Исходный `poetry.lock` сохранён: скрипт не перезаписывает его. Для Streamlit: `python -m poetry add --group ui streamlit`.
8. Поскольку в ZIP нет реальных секретов, `.env` **остаётся твоим**. Добавь в него настройки из `.env.example` по необходимости, не переписывая JWT и HF_TOKEN.
9. Проверить `python -m poetry run pytest tests/ -q`, `python -m poetry run python -m scripts.seed_db`, `python -m poetry run python run.py`, `/docs`, Ollama, опционально Qdrant + Docker. Не отправляй на GitHub до проверки локальной сборки.
10. Затем только при успешной проверке: `git push origin main`. Не нужен `git push --force`.

**Внимание:** подготовленные модули Steps 3–12 не были интеграционно протестированы на твоём Windows-ноутбуке. После применения могут потребоваться корректировки версий API библиотек, Docker, моделей и ресурсов. В `README.md` честно отражён статус и AI-assistance.

## Восстановление

Скрипт проверяет чистую ветку `main` перед стартом и не удаляет существующую `.env`. Если импорта не произошло, исходный репозиторий остался нетронутым. При ошибке посередине рабочая ветка может сохраниться; до повторного запуска проверь `git status` и Git-историю, не применяй `git reset --hard` без резервной копии.
