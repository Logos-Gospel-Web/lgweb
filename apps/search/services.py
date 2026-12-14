from datetime import date, datetime

from bs4 import BeautifulSoup
from django.utils.timezone import get_current_timezone

from packages.core.lang import LANGUAGES
from .infrastructure import meilisearch


def is_search_enabled() -> bool:
    return meilisearch.is_meilisearch_enabled()


def _normalize_content(content: str | None) -> str:
    soup = BeautifulSoup(content or '', 'lxml')
    return ''.join(el.text for el in soup.find_all('p', class_=False))


def _to_timestamp(value: date | None) -> int | None:
    if value is None:
        return None
    dt = datetime.combine(value, datetime.min.time(), tzinfo=get_current_timezone())
    return int(dt.timestamp())


def index_messages(messages):
    if not meilisearch.is_meilisearch_enabled():
        return

    messages = list(messages)
    if not messages or not meilisearch.ensure_indexes_ready():
        return

    for lang in LANGUAGES:
        documents = []
        stale_ids = []
        for message in messages:
            title = message.title[lang]
            if message.publish_date is None or not title:
                stale_ids.append(message.id)
                continue
            documents.append({
                'id': message.id,
                'title': title,
                'content': _normalize_content(message.content[lang]),
                'publish': _to_timestamp(message.publish_date),
                'enabled': message.enabled,
            })

        if documents:
            meilisearch.update_documents(lang, documents)
        if stale_ids:
            meilisearch.delete_documents(lang, stale_ids)


def delete_indexed_messages(ids):
    if not meilisearch.is_meilisearch_enabled():
        return

    ids = list(ids)
    if not ids or not meilisearch.ensure_indexes_ready():
        return

    for lang in LANGUAGES:
        meilisearch.delete_documents(lang, ids)


def _empty_search_result() -> dict:
    return {'hits': [], 'totalHits': 0, 'totalPages': 0}


def search_messages(lang, keyword: str, now: datetime, page: int, page_size: int):
    if not meilisearch.is_meilisearch_enabled() or not meilisearch.ensure_indexes_ready():
        return _empty_search_result()

    timestamp = int(now.timestamp())
    result = meilisearch.search_index(lang, {
        'q': keyword,
        'filter': ['enabled = true', f'publish <= {timestamp}'],
        'attributesToRetrieve': ['id'],
        'attributesToCrop': ['content:85'],
        'attributesToHighlight': ['title', 'content'],
        'highlightPreTag': '<span class="search__match">',
        'highlightPostTag': '</span>',
        'page': page,
        'hitsPerPage': page_size,
    })

    if not isinstance(result, dict) or not isinstance(result.get('hits'), list):
        return _empty_search_result()

    result.setdefault('totalHits', len(result['hits']))
    result.setdefault('totalPages', 1 if result['hits'] else 0)
    return result
