#!/usr/bin/env python3
"""Script to enqueue CSV import task and poll its status.

Usage:
  python scripts/trigger_celery_import.py /full/path/to/books.csv
"""
import sys
import time
import os

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print('Usage: python scripts/trigger_celery_import.py /path/to/books.csv')
        sys.exit(1)

    csv_path = sys.argv[1]
    # Prepare Django environment
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    sys.path.insert(0, project_root)
    os.environ.setdefault('DJANGO_SETTINGS_MODULE',
                          'sessions_and_cookies.settings')

    import django
    django.setup()

    from core.tasks import import_books_from_csv
    from celery.result import AsyncResult

    print('Enqueuing import task...')
    res = import_books_from_csv.delay(csv_path)
    print('Task id:', res.id)

    # Poll for status
    timeout = 300
    interval = 2
    waited = 0
    out_path = 'reports/celery_task_result.txt'
    os.makedirs(os.path.dirname(out_path), exist_ok=True)

    with open(out_path, 'w', encoding='utf-8') as fh:
        fh.write(f'Task id: {res.id}\n')
        while not res.ready() and waited < timeout:
            state = res.state
            print('State:', state)
            fh.write(f'[{time.asctime()}] State: {state}\n')
            time.sleep(interval)
            waited += interval
            # refresh result object
            res = AsyncResult(res.id)

        fh.write(f'Final state: {res.state}\n')
        try:
            fh.write(f'Result: {res.result}\n')
        except Exception as e:
            fh.write(f'Error reading result: {e}\n')

    print('Wrote task status to', out_path)
