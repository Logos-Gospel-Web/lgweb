from pathlib import Path
from django.core.exceptions import ObjectDoesNotExist
from django.urls import Resolver404, path, resolve, reverse
from django.utils import timezone, translation
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.core.files.storage import default_storage
from base64 import b64encode
from hashlib import sha256

from packages.core.lang import to_locale
from apps.content.models import SiteLanguage, Topic
from apps.content.selectors.pages import get_message, get_topic_by_slug
from apps.content.services.links import build_message_path, build_topic_path
from packages.infrastructure.abiword import convert_document_to_html
from packages.infrastructure.document_import import parse_imported_html
from apps.content.services.author import format_author

def admin_api(fn):
    def wrap(request: HttpRequest, *args, **kwargs):
        if not request.user.is_active or not request.user.is_staff:
            return HttpResponse(status=401)
        if request.method == 'OPTIONS':
            return HttpResponse(status=204)
        return fn(request, *args, **kwargs)

    return wrap

@admin_api
def upload_document_image_api(request: HttpRequest):
    if request.method != 'POST':
        return HttpResponse(status=405)
    uploaded_file = request.FILES['file']
    ext = Path(uploaded_file.name).suffix

    digest = sha256()
    for chunk in uploaded_file.chunks():
        digest.update(chunk)

    final_name = 'message/image/' + digest.hexdigest() + ext
    stored_name = default_storage.save(final_name, uploaded_file)

    return HttpResponse(status=200, content=default_storage.url(stored_name))

@admin_api
def import_document_api(request: HttpRequest):
    if request.method != 'POST':
        return HttpResponse(status=405)
    uploaded_file = request.FILES['file']
    html = convert_document_to_html(uploaded_file)

    if html is None:
        return HttpResponse(status=400)

    document = parse_imported_html(html)

    result = document.render_html()

    resp = HttpResponse(status=200, content=result)
    resp['x-data-title'] = b64encode(document.title.encode('utf-8'))
    resp['x-data-author'] = b64encode(document.author.encode('utf-8'))
    return resp

@admin_api
def copy_document_api(request: HttpRequest):
    if request.method != 'POST':
        return HttpResponse(status=405)
    data = request.POST
    language = data['language']
    content = data['content']
    author = data['author']
    title = data['title']
    position = int(data['position'])
    year = data['year']
    if 'slug' in data:
        slug = data['slug']
    else:
        topic_id = data['topic_id']
        topic = Topic.objects.get(pk=topic_id)
        slug = topic.slug
        author = format_author(author, topic.message_author_format[language])

    translation.activate(to_locale(language))

    document = parse_imported_html(content)
    document.author = author
    document.title = title

    path = build_message_path(slug, position, language)
    url = f'{request.scheme}://{request.get_host()}{path}'

    html = document.render_word_html(url, year)
    return HttpResponse(status=200, content=html)

@admin_api
def preview_link_api(request: HttpRequest):
    if request.method != 'POST':
        return HttpResponse(status=405)
    data = request.POST
    language = 'sc'
    position = int(data['position']) if 'position' in data else None
    if 'slug' in data:
        slug = data['slug']
    else:
        topic_id = data['topic_id']
        topic = Topic.objects.get(pk=topic_id)
        slug = topic.slug

    path = build_topic_path(slug, language) if position is None else build_message_path(slug, position, language)
    url = f'{request.scheme}://{request.get_host()}{path}'

    return HttpResponse(status=200, content=url)

def get_edit_url(request_path: str) -> str | None:
    try:
        match = resolve(request_path)
    except Resolver404:
        return None

    name = match.url_name
    kwargs = match.kwargs

    if name == 'home':
        lang = kwargs.get('lang')
        if SiteLanguage.objects.filter(pk=lang).exists():
            return reverse('admin:app_sitelanguage_change', args=[lang])
        return None

    try:
        if name == 'topic':
            topic = get_topic_by_slug(
                kwargs['slug'], kwargs['lang'], timezone.now(), with_messages=False,
            )
            return reverse('admin:app_topic_change', args=[topic.id])
        if name == 'message':
            number = kwargs.get('number', '')
            if len(number) != 2:
                return None
            message = get_message(
                kwargs['slug'], int(number) - 1, kwargs['lang'], timezone.now(),
            )
            return reverse('admin:app_message_change', args=[message.id])
    except (KeyError, TypeError, ValueError, ObjectDoesNotExist):
        return None

    return None

@admin_api
def edit_url_api(request: HttpRequest):
    if request.method != 'GET':
        return HttpResponse(status=405)

    return JsonResponse({ 'url': get_edit_url(request.GET.get('path', '')) })
