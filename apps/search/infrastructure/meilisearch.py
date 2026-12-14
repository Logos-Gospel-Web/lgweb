import json
import logging
import urllib.error
import urllib.request

from packages.core import config
from packages.core.lang import LANGUAGES


logger = logging.getLogger(__name__)

_indexes_ready = False
_indexes_configured = False


def _base_url() -> str:
    return config.meilisearch_url()


def _timeout() -> float:
    return config.meilisearch_timeout()


def _headers() -> dict[str, str]:
    headers = {'Content-Type': 'application/json'}
    key = config.meilisearch_master_key()
    if key:
        headers['Authorization'] = 'Bearer ' + key
    return headers


def is_meilisearch_enabled() -> bool:
    return bool(_base_url())


def _reset_index_readiness():
    global _indexes_ready, _indexes_configured
    _indexes_ready = False
    _indexes_configured = False


def _send_request(method: str, path: str, body=None):
    base_url = _base_url()
    if not base_url:
        return None

    req = urllib.request.Request(
        base_url + path,
        data=json.dumps(body).encode('utf-8') if body is not None else None,
        method=method,
        headers=_headers(),
    )

    try:
        with urllib.request.urlopen(req, timeout=_timeout()) as response:
            response_data = response.read().decode('utf-8')
            return json.loads(response_data)
    except urllib.error.HTTPError as e:
        try:
            error_body = e.read().decode('utf-8')[:500]
        except (OSError, UnicodeDecodeError):
            error_body = ''
        logger.warning(
            'Meilisearch %s %s failed with %s: %s',
            method, path, e.code, error_body,
        )
        _reset_index_readiness()
        return None
    except (urllib.error.URLError, TimeoutError, OSError, ValueError) as e:
        logger.warning('Meilisearch %s %s failed: %s', method, path, e)
        _reset_index_readiness()
        return None


def _create_index(lang) -> bool:
    return _send_request('POST', '/indexes', {
        'uid': lang,
        'primaryKey': 'id',
    }) is not None


def _configure_index(lang) -> bool:
    responses = [
        _send_request('PUT', f'/indexes/{lang}/settings/localized-attributes', [{
            'locales': ['cmn'],
            'attributePatterns': ['title', 'content'],
        }]),
        _send_request('PUT', f'/indexes/{lang}/settings/filterable-attributes', [
            {
                'attributePatterns': ['enabled'],
                'features': {
                    'facetSearch': False,
                    'filter': {
                        'equality': True,
                        'comparison': False
                    }
                }
            },
            {
                'attributePatterns': ['publish'],
                'features': {
                    'facetSearch': False,
                    'filter': {
                        'equality': False,
                        'comparison': True
                    }
                }
            }
        ]),
        _send_request('PUT', f'/indexes/{lang}/settings/searchable-attributes', ['title', 'content']),
        _send_request('PUT', f'/indexes/{lang}/settings/prefix-search', 'disabled'),
    ]
    return all(response is not None for response in responses)


def _get_indexes_response():
    return _send_request('GET', '/indexes')


def _ensure_indexes_exist() -> bool:
    global _indexes_ready
    if not is_meilisearch_enabled():
        return False
    if _indexes_ready:
        return True

    resp = _get_indexes_response()
    if not isinstance(resp, dict) or not isinstance(resp.get('results'), list):
        logger.warning('Meilisearch returned an invalid index list')
        return False

    existing = {
        item.get('uid')
        for item in resp['results']
        if isinstance(item, dict)
    }
    for lang in set(LANGUAGES) - existing:
        if not _create_index(lang):
            return False

    _indexes_ready = True
    return True


def _ensure_configs() -> bool:
    global _indexes_configured
    if not is_meilisearch_enabled():
        return False
    if _indexes_configured:
        return True

    for lang in LANGUAGES:
        if not _configure_index(lang):
            return False

    _indexes_configured = True
    return True


def ensure_indexes_ready() -> bool:
    return _ensure_indexes_exist() and _ensure_configs()


def update_documents(lang, documents: list) -> bool:
    return _send_request('POST', f'/indexes/{lang}/documents', documents) is not None


def delete_documents(lang, ids: list[str]) -> bool:
    return _send_request('POST', f'/indexes/{lang}/documents/delete-batch', ids) is not None


def search_index(lang, body: dict):
    return _send_request('POST', f'/indexes/{lang}/search', body)
