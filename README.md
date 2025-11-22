# Проект: Sessions & ORM-оптимізація + Celery (демо)

Це демонстраційний проект на Django, де показано приклади роботи з сесіями/cookies,
оптимізацією ORM-запитів, кешування та асинхронної обробки завдань через Celery.

Основні можливості
- Форма входу: ім'я записується в cookie, вік – у сесію.
- Моделі: `Author`, `Book`, `Review`.
- Приклади необроблених та оптимізованих запитів (N+1 -> `select_related` / `prefetch_related`).
- Кешування списку книг + middleware для віддачі кешу анонімним користувачам.
- Celery таск для імпорту книг із CSV (+ консольний email backend за замовчуванням).
- Утиліти: `populate_test_data`, `measure_performance`, `scripts/trigger_celery_import.py`.
Швидкий старт (macOS, zsh)
1. Створіть та активуйте віртуальне оточення, встановіть залежності:

``` bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
````

2. Застосуйте міграції та (за потреби) створіть суперкористувача:

``` bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
````

3. Заповніть тестовими даними (приблизно 60 книг та відгуки):

``` bash
python manage.py populate_test_data
````

4. Запустіть сервер dev:

``` bash
python manage.py runserver
````

5. Відкрийте у браузері основні сторінки:
- `http://127.0.0.1:8000/` - форма входу (cookies + session)
- `http://127.0.0.1:8000/greeting/` - привітання
- `http://127.0.0.1:8000/books/` - список книг (кешується)
- `http://127.0.0.1:8000/books/compare/` - порівняння необроблених/оптимізованих запитів

Debug toolbar (рекомендовано)
1. Встановіть:
``` bash
pip install django-debug-toolbar
````

2. У `settings.py` додайте `debug_toolbar` у `INSTALLED_APPS`, `debug_toolbar.middleware.DebugToolbarMiddleware` в `MIDDLEWARE` та `INTERNAL_IPS = ['127.0.0.1']`.
3. Перезапустіть сервер і відкрийте `/books/` - з'явиться праворуч тулбар; у ньому відкрийте панель `SQL` для аналізу.

Вимірювання продуктивності
- Запуск автоматичного виміру:

``` bash
python manage.py measure_performance --runs=20 --outfile=reports/perf_results.csv
````

Файли та скріншоти для звіту (рекомендовані)
- `docs/screenshots/debug_sql.png` - панель SQL з debug‑toolbar
- `docs/screenshots/debug_timing.png` - панель Timing (опціонально)
- `docs/screenshots/measure_performance_output.png` - скрін терміналу з виведенням `measure_performance`
- `reports/perf_results.csv` - CSV з результатами
- `docs/screenshots/celery_worker.png` - скрін терміналу воркера Celery (Task received / succeeded)
- `reports/celery_task_result.txt` - результат роботи `scripts/trigger_celery_import.py`
- `reports/celery_log_tail.txt` - tail логів воркера
- `sql/explain_book_reviews.txt` - EXPLAIN/план запиту (опціонально)

Celery (коротко)
1. Встановіть Redis і запустіть його (якщо використовуєте Redis):

``` bash
brew install redis # якщо не встановлено
brew services start redis
redis-cli ping # має повернути PONG
````

2. В окремому терміналі запустіть воркер:

``` bash
source .venv/bin/activate
mkdir -p logs
celery -A sessions_and_cookies worker -l info | tee logs/celery.log
````

3. Надішліть завдання (скрипт):

``` bash
python scripts/trigger_celery_import.py /full/path/to/sample_books.csv
````

Скриншоти робіть за допомогою macOS shortcuts або команди:

``` bash
mkdir -p docs/screenshots
screencapture -i docs/screenshots/debug_sql.png
screencapture -i docs/screenshots/measure_performance_output.png
screencapture -i docs/screenshots/celery_worker.png
````

Збереження логів та tail для репозиторію:

``` bash
tail -n 200 logs/celery.log > reports/celery_log_tail.txt
````

Коміт та завантаження в GitHub:

``` bash
git add docs/screenshots/* reports/* sql/*
git commit -m "Add screenshots, perf results and celery logs"
git push origin main
````

Документи
- `docs/report.md` — шаблон звіту