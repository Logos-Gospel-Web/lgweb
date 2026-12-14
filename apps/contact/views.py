from django.shortcuts import render
from django.utils.translation import gettext as _
from django.http import HttpRequest, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django_ratelimit.core import is_ratelimited
import re

from packages.core.lang import Language
from apps.contact.models import Contact
from apps.content.services.request_info import get_request_ip
from packages.infrastructure.email_notifications import send_contact_notification
from packages.core.http.cache import use_cache
from packages.core.http.context import SiteContext, with_site_context, format_page_title
from packages.core.http.responses import SeeOtherResponse

_FORM_FIELD_TOKENS = {
    'name': '3nj99LU9Ko',
    'email': 'Q0WBqMTnIu',
    'comment': 'Lzkq2MOlID',
    'extra': 'AKtANrG3H0',
}

def normalize_email(email: str) -> str:
    if len(email) < 6:
        return ''
    if '@' not in email:
        return ''
    email = re.sub(r'^[\s\0.]+|[\s\0.]+$', '', email)
    local, domain = email.split('@')
    if domain.endswith('-'):
        return ''
    if not re.match(r'^[a-zA-Z0-9-]+(\.[a-zA-Z0-9-]+)+$', domain):
        return ''
    if not re.match(r"^[a-zA-Z0-9!#$%&'*+/=?^_`{|}~.-]+$", local):
        return ''
    return f'{local}@{domain}'

# consider bot if comment consist of only one word
bot_value_re = re.compile(r'^[a-zA-Z0-9]+$')

def validate_contact_submission(values):
    extra = values.get(_FORM_FIELD_TOKENS['extra'], '')

    if extra:
        return dict(), dict(), True

    name = values.get(_FORM_FIELD_TOKENS['name'], '')
    email = values.get(_FORM_FIELD_TOKENS['email'], '')
    comment = values.get(_FORM_FIELD_TOKENS['comment'], '')

    if bot_value_re.match(comment) and bot_value_re.match(name):
        return dict(), dict(), True

    errors = dict()

    if not name or len(name) > 50:
        errors['name'] = _('請輸入您的姓名')
    elif not re.match(r'^[\s.,A-Za-z\u3000\u3400-\u4DBF\u4E00-\u9FFF]+$', name):
        errors['name'] = _('請使用中文或英文字母填寫姓名')

    if not email or len(email) > 100:
        errors['email'] = _('請輸入您的電郵')
    else:
        clean_email = normalize_email(email)
        if clean_email:
            email = clean_email
        else:
            errors['email'] = _('請輸入正確電郵')

    if not comment:
        errors['comment'] = _('請輸入內容')

    return { 'name': name, 'email': email, 'comment': comment }, errors, False

def create_contact_submission(values, **kwargs):
    contact_submission = Contact(**values, **kwargs)
    contact_submission.save()
    return contact_submission.id

_CONTACT_COOKIE_KEY = 'contact_success'
_CONTACT_COOKIE_VALUE = '1'

def is_contact_success(request: HttpRequest) -> bool:
    return request.COOKIES.get(_CONTACT_COOKIE_KEY) == _CONTACT_COOKIE_VALUE

@csrf_exempt
@with_site_context(allow_post=True)
@use_cache(is_cache_disabled=is_contact_success)
def contact_page(request: HttpRequest, context: SiteContext, lang: Language) -> HttpResponse:
    status = ''
    sent = False
    failed = False

    if request.method == 'POST':
        values, errors, is_bot = validate_contact_submission(request.POST)
        failed = len(errors) > 0

        if not failed and not is_bot:
            if is_ratelimited(request, key='ip', group='contact', rate='5/m', method='POST', increment=True):
                status = _('發送次數超出頻次限制，請稍後再嘗試。')
                failed = True
            else:
                contact_id = create_contact_submission(
                    values,
                    ip_address=get_request_ip(request),
                    language=lang,
                )
                send_contact_notification(contact_id, context.base_url, values['name'], values['email'], values['comment'])

        if not failed:
            resp = SeeOtherResponse(request.path)
            resp.set_cookie(key=_CONTACT_COOKIE_KEY, value=_CONTACT_COOKIE_VALUE, path=request.path, httponly=True, samesite='Strict')
            return resp
    else:
        values, errors = dict(), dict()
        if is_contact_success(request):
            sent = True
            status = _('您的訊息已經成功發出。')

    resp = render(request, 'site/pages/contact.html', {
        **context.to_dict(),
        'title': format_page_title(_('聯絡我們')),
        'keys': _FORM_FIELD_TOKENS,
        'values': values,
        'errors': errors,
        'status': status,
        'sent': sent,
    })

    if sent:
        resp.delete_cookie(key=_CONTACT_COOKIE_KEY, path=request.path, samesite='Strict')

    if failed:
        resp.status_code = 400

    return resp
