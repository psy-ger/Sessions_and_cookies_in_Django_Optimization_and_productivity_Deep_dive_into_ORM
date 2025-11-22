import time
from django.shortcuts import render, redirect
from django.views.decorators.http import require_http_methods
from django.core.cache import cache
from django.db import connection
from django.db.models import Avg, Count
from django.utils import timezone

from .forms import LoginForm
from .models import Author, Book, Review


@require_http_methods(['GET', 'POST'])
def login_view(request):
    form = LoginForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        name = form.cleaned_data['name']
        age = form.cleaned_data['age']
        # store name in cookie, age in session
        response = redirect('core:greeting')
        max_age = 60 * 60 * 24 * 7  # one week
        expires = timezone.now() + timezone.timedelta(seconds=max_age)
        response.set_cookie('name', name, max_age=max_age, expires=expires)
        request.session['age'] = age
        request.session.modified = True
        return response
    # attempt to prefill the form from cookie/session
    initial = {}
    if 'name' in request.COOKIES:
        initial['name'] = request.COOKIES.get('name')
    if 'age' in request.session:
        initial['age'] = request.session.get('age')
    if not form.is_bound:
        form = LoginForm(initial=initial)
    return render(request, 'core/login.html', {'form': form})


def greeting_view(request):
    name = request.COOKIES.get('name')
    age = request.session.get('age')
    if not name or age is None:
        return redirect('core:login')

    # Sliding cookie extension on activity
    response = render(request, 'core/greeting.html',
                      {'name': name, 'age': age})
    # extend cookie expiry
    max_age = 60 * 60 * 24 * 7
    expires = timezone.now() + timezone.timedelta(seconds=max_age)
    response.set_cookie('name', name, max_age=max_age, expires=expires)
    return response


def logout_view(request):
    response = redirect('core:login')
    # clear cookie
    response.delete_cookie('name')
    # clear session
    request.session.flush()
    return response


def book_list_view(request):
    # Cached result key
    cache_key = 'book_list_page'
    cached = cache.get(cache_key)
    if cached:
        return cached

    # Use select_related for author
    books = Book.objects.select_related(
        'author').prefetch_related('reviews').all()[:200]
    response = render(request, 'core/book_list.html', {'books': books})
    # Cache for 60 seconds
    cache.set(cache_key, response, 60)
    return response


def compare_queries_view(request):
    # Unoptimized
    start = time.perf_counter()
    books_raw = list(Book.objects.all())
    raw_time = time.perf_counter() - start

    # Optimized
    start = time.perf_counter()
    books_opt = list(Book.objects.select_related(
        'author').prefetch_related('reviews').all())
    opt_time = time.perf_counter() - start

    return render(request, 'core/metrics.html', {
        'raw_time': raw_time,
        'opt_time': opt_time,
        'raw_count': len(books_raw),
        'opt_count': len(books_opt),
    })


def annotations_view(request):
    # average rating per author and review counts per book
    authors = Author.objects.annotate(avg_rating=Avg('books__reviews__rating'))
    books = Book.objects.annotate(review_count=Count('reviews'))
    return render(request, 'core/annotations.html', {'authors': authors, 'books': books})


def raw_sql_view(request):
    # Find authors who have books with more than 10 reviews using raw SQL safely
    sql = '''
    SELECT a.id, a.name FROM core_author a
    JOIN core_book b ON b.author_id = a.id
    JOIN (
      SELECT book_id, COUNT(*) AS cnt FROM core_review GROUP BY book_id
    ) r ON r.book_id = b.id
    WHERE r.cnt > %s
    GROUP BY a.id
    '''
    threshold = int(request.GET.get('threshold', 10))
    with connection.cursor() as cursor:
        cursor.execute(sql, [threshold])
        rows = cursor.fetchall()

    return render(request, 'core/raw_sql.html', {'rows': rows, 'threshold': threshold})
