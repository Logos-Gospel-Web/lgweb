from os import environ


def _env(name: str, default: str = '') -> str:
    return environ.get(name, default)


def main_url() -> str:
    return _env('MAIN_URL')


def contact_email() -> str:
    return _env('CONTACT_EMAIL')


def force_https_enabled() -> bool:
    return bool(_env('FORCE_HTTPS'))


def head_injection_html() -> str:
    return _env('HEAD_INJECT')


def goatcounter_hostname() -> str:
    return _env('GOATCOUNTER_HOSTNAME')


def meilisearch_url() -> str:
    return _env('MEILI_URL').rstrip('/')


def meilisearch_timeout() -> float:
    try:
        return float(_env('MEILI_TIMEOUT', '5'))
    except ValueError:
        return 5.0


def meilisearch_master_key() -> str:
    return _env('MEILI_MASTER_KEY')


def abiword_url() -> str:
    return _env('ABIWORD_URL').rstrip('/')


def abiword_timeout() -> float:
    try:
        return float(_env('ABIWORD_TIMEOUT', '30'))
    except ValueError:
        return 30.0


def brevo_api_key() -> str:
    return _env('BREVO_API_KEY')


def contact_form_recipients() -> list[str]:
    return [x.strip() for x in _env('CONTACT_FORM_RECIPIENTS').split(',') if x]


def contact_form_template_id() -> int:
    return int(_env('CONTACT_FORM_TEMPLATE_ID', '0'))


def brevo_smtp_login() -> str:
    return _env('BREVO_SMTP_LOGIN')


def brevo_smtp_key() -> str:
    return _env('BREVO_SMTP_KEY')


def brevo_ping_target() -> str:
    return _env('BREVO_PING_TARGET').strip()
