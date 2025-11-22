from django.core.cache import cache
from django.utils.deprecation import MiddlewareMixin


class AnonymousCacheMiddleware(MiddlewareMixin):
    """
    Simple middleware that caches the response of the books list for anonymous users.
    It expects the view to set a cache key `book_list_page` otherwise it will not interfere.
    """

    def process_request(self, request):
        if request.user.is_authenticated:
            return None
        # try to serve cached response for book list
        if request.path == '/books/' or request.path.endswith('/books/'):
            resp = cache.get('book_list_page')
            if resp:
                return resp
        return None
