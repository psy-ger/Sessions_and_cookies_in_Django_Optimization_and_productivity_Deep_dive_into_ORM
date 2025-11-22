from django.core.management.base import BaseCommand
from core.models import Author, Book, Review
import random
from datetime import date


class Command(BaseCommand):
    help = 'Populate test data: authors, books, reviews'

    def handle(self, *args, **options):
        authors = []
        for i in range(10):
            a = Author.objects.create(name=f'Author {i+1}')
            authors.append(a)

        books = []
        for i in range(60):
            b = Book.objects.create(
                title=f'Book {i+1}',
                author=random.choice(authors),
                published=date(2000 + (i % 20), 1, 1)
            )
            books.append(b)

        for b in books:
            for _ in range(random.randint(0, 20)):
                Review.objects.create(
                    book=b, rating=random.randint(1, 5), text='Sample')

        self.stdout.write(self.style.SUCCESS(
            'Populated authors, books and reviews'))
