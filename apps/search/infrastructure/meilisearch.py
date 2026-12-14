import json
import logging
import urllib.error
import urllib.request

from packages.core import config
from packages.core.lang import LANGUAGES


logger = logging.getLogger(__name__)

_had_ensured_indexes_exist = False
_had_ensured_configs = False


def _base_url() -> str:
    return config.meili_url()


def _timeout() -> float:
    return config.meili_timeout()


def _headers() -> dict[str, str]:
    headers = {'Content-Type': 'application/json'}
    key = config.meili_master_key()
    if key:
        headers['Authorization'] = 'Bearer ' + key
    return headers


def is_meili_enabled() -> bool:
    return bool(_base_url())


def _reset_ensure_flags():
    global _had_ensured_indexes_exist, _had_ensured_configs
    _had_ensured_indexes_exist = False
    _had_ensured_configs = False


def _send_request(method: str, url: str, body=None):
    base_url = _base_url()
    if not base_url:
        return None

    req = urllib.request.Request(
        base_url + url,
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
            method, url, e.code, error_body,
        )
        _reset_ensure_flags()
        return None
    except (urllib.error.URLError, TimeoutError, OSError, ValueError) as e:
        logger.warning('Meilisearch %s %s failed: %s', method, url, e)
        _reset_ensure_flags()
        return None


def _create_index(lang) -> bool:
    return _send_request('POST', '/indexes', {
        'uid': lang,
        'primaryKey': 'id',
    }) is not None


def _config_index(lang) -> bool:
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


def _list_indexes():
    return _send_request('GET', '/indexes')


def _ensure_indexes_exist() -> bool:
    global _had_ensured_indexes_exist
    if not is_meili_enabled():
        return False
    if _had_ensured_indexes_exist:
        return True

    resp = _list_indexes()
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

    _had_ensured_indexes_exist = True
    return True


def _ensure_configs() -> bool:
    global _had_ensured_configs
    if not is_meili_enabled():
        return False
    if _had_ensured_configs:
        return True

    for lang in LANGUAGES:
        if not _config_index(lang):
            return False

    _had_ensured_configs = True
    return True


def _ensure_indexes() -> bool:
    return _ensure_indexes_exist() and _ensure_configs()


def _update_documents(lang, documents: list) -> bool:
    return _send_request('POST', f'/indexes/{lang}/documents', documents) is not None


def _delete_documents(lang, ids: list[str]) -> bool:
    return _send_request('POST', f'/indexes/{lang}/documents/delete-batch', ids) is not None


def _search(lang, body: dict):
    return _send_request('POST', f'/indexes/{lang}/search', body)
