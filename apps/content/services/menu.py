from datetime import datetime
from django.core.cache import caches
from django.db.models import Prefetch
from ..models import ParentMenuItem, ChildMenuItem

_MENU_CACHE_KEY = '__MENU__'

def _query_menu(now: datetime):
    menu = ParentMenuItem.objects\
        .filter_visible_items(now, True)\
        .prefetch_related(
            Prefetch(
                'children',
                queryset=ChildMenuItem.objects\
                    .filter_visible_items(now, False))
        )\
        .all()
    return [item for item in menu if item.children.exists() or item.page is not None]

def get_menu(now: datetime, use_cache = True) -> list:
    if use_cache:
        return caches['components'].get_or_set(_MENU_CACHE_KEY, lambda: _query_menu(now))
    else:
        return _query_menu(now)
