from django.core.cache import caches
from packages.core import config
from urllib.request import urlopen

from .content_visibility import has_newly_visible_content
from packages.core.debounce import debounce


def _purge():
    caches['default'].clear()
    caches['etag'].clear()
    caches['components'].clear()
    # print('cache purged')

@debounce(0.5)
def purge_cache():
    main_url = config.main_url()
    if main_url:
        # print('send purge_cache request')
        urlopen(f'http://{main_url}/private/purge_cache').close()
    else:
        has_newly_visible_content()
        _purge()

@debounce(0.5)
def purge_cache_if_needed():
    main_url = config.main_url()
    if main_url:
        # print('send purge_cache_if_needed request')
        urlopen(f'http://{main_url}/private/purge_cache_if_needed').close()
    elif has_newly_visible_content():
        _purge()
