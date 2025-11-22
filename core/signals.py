from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.core.cache import cache
from .models import Book


@receiver(post_save, sender=Book)
@receiver(post_delete, sender=Book)
def invalidate_book_list_cache(sender, instance, **kwargs):
    cache.delete('book_list_page')
