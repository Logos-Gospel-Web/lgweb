from datetime import date, datetime

from bs4 import BeautifulSoup
from django.utils.timezone import get_current_timezone

from packages.core.lang import LANGUAGES
from .infrastructure import meilisearch as client


def is_meili_enabled() -> bool:
    return client.is_meili_enabled()


def _normalize_content(content: str | None) -> str:
    soup = BeautifulSoup(content or '', 'lxml')
    return ''.join(el.text for el in soup.find_all('p', class_=False))


def _to_timestamp(value: date | None) -> int | None:
    if value is None:
        return None
    dt = datetime.combine(value, datetime.min.time(), tzinfo=get_current_timezone())
    return int(dt.timestamp())


def meili_update_messages(messages):
    if not client.is_meili_enabled():
        return

    messages = list(messages)
    if not messages or not client._ensure_indexes():
        return

    for lang in LANGUAGES:
        documents = []
        stale_ids = []
        for message in messages:
            title = message.title[lang]
            if message.publish is None or not title:
                stale_ids.append(message.id)
                continue
            documents.append({
                'id': message.id,
                'title': title,
                'content': _normalize_content(message.content[lang]),
                'publish': _to_timestamp(message.publish),
                'enabled': message.enabled,
            })

        if documents:
            client._update_documents(lang, documents)
        if stale_ids:
            client._delete_documents(lang, stale_ids)


def meili_delete_messages(ids):
    if not client.is_meili_enabled():
        return

    ids = list(ids)
    if not ids or not client._ensure_indexes():
        return

    for lang in LANGUAGES:
        client._delete_documents(lang, ids)


def _empty_search_result() -> dict:
    return {'hits': [], 'totalHits': 0, 'totalPages': 0}


def meili_search(lang, keyword: str, now: datetime, page: int, pagesize: int):
    if not client.is_meili_enabled() or not client._ensure_indexes():
        return _empty_search_result()

    timestamp = int(now.timestamp())
    result = client._search(lang, {
        'q': keyword,
        'filter': ['enabled = true', f'publish <= {timestamp}'],
        'attributesToRetrieve': ['id'],
        'attributesToCrop': ['content:85'],
        'attributesToHighlight': ['title', 'content'],
        'highlightPreTag': '<span class="search__match">',
        'highlightPostTag': '</span>',
        'page': page,
        'hitsPerPage': pagesize,
    })

    if not isinstance(result, dict) or not isinstance(result.get('hits'), list):
        return _empty_search_result()

    result.setdefault('totalHits', len(result['hits']))
    result.setdefault('totalPages', 1 if result['hits'] else 0)
    return result
