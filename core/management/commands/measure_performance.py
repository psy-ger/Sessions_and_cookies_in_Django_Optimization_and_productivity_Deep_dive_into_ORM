from django.core.management.base import BaseCommand
from django.db import connection
from core.models import Book
import time
import csv
import os


class Command(BaseCommand):
    help = 'Measure performance of unoptimized vs optimized ORM queries'

    def add_arguments(self, parser):
        parser.add_argument('--runs', type=int, default=10,
                            help='Number of runs for each test')
        parser.add_argument(
            '--outfile', type=str, default='reports/perf_results.csv', help='CSV output file')

    def handle(self, *args, **options):
        runs = options['runs']
        outfile = options['outfile']
        os.makedirs(os.path.dirname(outfile), exist_ok=True)

        results = []
        self.stdout.write(f'Starting {runs} runs for each test...')

        for i in range(1, runs + 1):
            # raw (unoptimized)
            start = time.perf_counter()
            list(Book.objects.all())
            raw_time = time.perf_counter() - start

            # optimized
            start = time.perf_counter()
            list(Book.objects.select_related(
                'author').prefetch_related('reviews').all())
            opt_time = time.perf_counter() - start

            results.append((i, raw_time, opt_time))
            self.stdout.write(
                f'Run {i}: raw={raw_time:.6f}s opt={opt_time:.6f}s')

        # write CSV
        with open(outfile, 'w', newline='', encoding='utf-8') as fh:
            writer = csv.writer(fh)
            writer.writerow(['run', 'raw_time', 'opt_time'])
            for row in results:
                writer.writerow(row)

        avg_raw = sum(r[1] for r in results) / len(results)
        avg_opt = sum(r[2] for r in results) / len(results)
        self.stdout.write(self.style.SUCCESS(f'Wrote results to {outfile}'))
        self.stdout.write(self.style.SUCCESS(
            f'Average raw: {avg_raw:.6f}s, optimized: {avg_opt:.6f}s'))
