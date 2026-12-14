from django.dispatch import receiver

from packages.core.events import cache_invalidation_requested
from .services.purge import purge_cache


@receiver(cache_invalidation_requested)
def cache_invalidation_requested_handler(sender, **kwargs):
    purge_cache()
