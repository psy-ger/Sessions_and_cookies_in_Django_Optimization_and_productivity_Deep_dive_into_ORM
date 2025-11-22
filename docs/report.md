# Отчет по выполнению задания: Сессии, Кеширование, Оптимизация ORM и Celery

## Краткое резюме
Опишите цель: реализовать хранение имени в cookie и возраста в сессии, оптимизировать ORM запросы, настроить кеширование и показать работу Celery.

## Окружение
- OS: macOS
- Python: (вывести `python --version`)
- Django: (вывести `python -m django --version`)
- Redis: (если используется)

## Что реализовано
- App `core` с формой входа (имя → cookie, возраст → session)
- Модели: `Author`, `Book`, `Review`
- Скриншоты django-debug-toolbar и SQL
- Команда `populate_test_data` для генерации тестовых данных
- Команда `measure_performance` для замеров производительности
- Скрипт `scripts/trigger_celery_import.py` для запуска и опроса задач Celery

## Методика измерений
- Использовалась команда `python manage.py measure_performance --runs=10 --outfile=reports/perf_results.csv`
- Также вручную сравнивалось через `/books/compare/` view и панели django-debug-toolbar

## Результаты
- Приложите таблицу со средними значениями и стандартным отклонением по результатам CSV
- Ссылки на скриншоты в `docs/screenshots/`

## Debug-toolbar найденные проблемы и исправления
- Кратко: N+1 запросы для авторов/книг → исправлено через `select_related('author')` и `prefetch_related('reviews')`

## Celery
- Запуск: `celery -A sessions_and_cookies worker -l info`
- Скрипт для триггера: `python scripts/trigger_celery_import.py /path/to/books.csv`
- Логи/результаты: `reports/celery_task_result.txt`, `logs/celery.log`

## Выводы и рекомендации
- Использовать Redis/Memcached в продакшене для кеша
- Добавить дополнительные индексы для больших таблиц
