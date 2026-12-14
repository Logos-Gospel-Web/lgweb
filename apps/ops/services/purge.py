from django.core.cache import caches
from urllib.request import urlopen

from packages.core import config
from packages.core.debounce import debounce

_visibility_checker = None


def register_visibility_checker(checker):
    global _visibility_checker
    _visibility_checker = checker


def _visibility_checker_reports_visible() -> bool:
    if _visibility_checker is None:
        return False
    return _visibility_checker()


def _clear_local_caches():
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
        _visibility_checker_reports_visible()
        _clear_local_caches()


@debounce(0.5)
def purge_cache_if_needed():
    main_url = config.main_url()
    if main_url:
        # print('send purge_cache_if_needed request')
        urlopen(f'http://{main_url}/private/purge_cache_if_needed').close()
    elif _visibility_checker_reports_visible():
        _clear_local_caches()
