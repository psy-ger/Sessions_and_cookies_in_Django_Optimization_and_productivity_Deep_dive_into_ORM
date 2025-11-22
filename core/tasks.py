from celery import shared_task
import csv
from django.core.mail import send_mail
from django.conf import settings
from .models import Author, Book


@shared_task(bind=True)
def import_books_from_csv(self, csv_path):
    """Import books from CSV: expects columns title,author"""
    created = 0
    with open(csv_path, newline='', encoding='utf-8') as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            author_name = row.get('author') or 'Unknown'
            author, _ = Author.objects.get_or_create(name=author_name)
            Book.objects.create(title=row.get(
                'title', 'Untitled'), author=author)
            created += 1

    # send confirmation email (console backend in dev)
    send_mail('Import finished', f'Imported {created} books', settings.DEFAULT_FROM_EMAIL if hasattr(
        settings, 'DEFAULT_FROM_EMAIL') else 'noreply@example.com', [settings.ADMINS[0][1]] if getattr(settings, 'ADMINS', None) else [])
    return {'created': created}
