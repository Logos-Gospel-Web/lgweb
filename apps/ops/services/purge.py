from django.core.cache import caches
from urllib.request import urlopen

from packages.core import config
from packages.core.debounce import debounce

_content_checker = None


def register_content_checker(checker):
    global _content_checker
    _content_checker = checker


def _has_newly_visible_content() -> bool:
    if _content_checker is None:
        return False
    return _content_checker()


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
        _has_newly_visible_content()
        _purge()


@debounce(0.5)
def purge_cache_if_needed():
    main_url = config.main_url()
    if main_url:
        # print('send purge_cache_if_needed request')
        urlopen(f'http://{main_url}/private/purge_cache_if_needed').close()
    elif _has_newly_visible_content():
        _purge()
