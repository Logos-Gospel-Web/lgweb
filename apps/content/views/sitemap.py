from datetime import datetime
from django.urls import reverse
from django.shortcuts import redirect
from django.http import HttpRequest, HttpResponse
from django.utils.timezone import get_current_timezone

from packages.core.lang import LANGUAGES, is_valid_language
from ..models import Message
from ..services.links import build_topic_path, build_message_path
from packages.core.http.cache import use_cache
from packages.core.http.context import get_base_url

def collect_static_urls(base_url):
    return [[(lang, base_url + reverse(page, args=(lang,))) for lang in LANGUAGES] for page in ('home', 'contact')]

def collect_message_urls(base_url):
    now = datetime.now(tz=get_current_timezone())
    messages = Message.objects\
        .select_related('topic')\
        .filter(enabled=True, publish_date__lte=now, topic__enabled=True, topic__publish_date__lte=now)
    topics = dict()
    output = []
    for message in messages:
        if message.topic.id not in topics:
            topics[message.topic.id] = [(lang, base_url + build_topic_path(message.topic.slug, lang)) for lang in LANGUAGES if message.topic.title[lang]]
        output.append(
            [(lang, base_url + build_message_path(message.topic.slug, message.position, lang)) for lang in LANGUAGES if message.title[lang] and message.topic.title[lang]]
        )
    return output + list(topics.values())

def collect_all_urls(base_url):
    return collect_static_urls(base_url) + collect_message_urls(base_url)

def filter_urls_by_lang(url_groups, lang):
    return [[(language, url) for language, url in group if language == lang] for group in url_groups]

_hreflangs = {
    'tc': 'zh-TW',
    'sc': 'zh-CN',
}

def render_alternate_links(alternate_group):
    if len(alternate_group) > 1:
        return ''.join([f'<xhtml:link rel="alternate" hreflang="{_hreflangs[lang]}" href="{url}"></xhtml:link>' for lang, url in alternate_group])
    return ''

def render_url_entry(alternate_group):
    alternate_links = render_alternate_links(alternate_group)
    return ''.join([f'<url><loc>{url}</loc>{alternate_links}</url>' for _, url in alternate_group])

def build_sitemap_xml(url_groups):
    return '<?xml version="1.0" encoding="utf-8" ?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">' +\
        ''.join([render_url_entry(group) for group in url_groups]) +\
        '</urlset>'

@use_cache()
def sitemap_with_lang(request: HttpRequest, lang) -> HttpResponse:
    if not is_valid_language(lang):
        return redirect('sitemap')
    base_url = get_base_url(request)
    url_groups = collect_all_urls(base_url)
    url_groups = filter_urls_by_lang(url_groups, lang)
    content = build_sitemap_xml(url_groups)
    resp = HttpResponse(status=200, content=content, content_type='application/xml; charset=utf-8')
    return resp

@use_cache()
def sitemap(request: HttpRequest) -> HttpResponse:
    base_url = get_base_url(request)
    url_groups = collect_all_urls(base_url)
    content = build_sitemap_xml(url_groups)
    resp = HttpResponse(status=200, content=content, content_type='application/xml; charset=utf-8')
    return resp
