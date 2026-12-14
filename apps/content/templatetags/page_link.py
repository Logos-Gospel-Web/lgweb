from django import template
from django.urls import reverse, resolve

from ..services.links import build_topic_path, build_message_path

register = template.Library()

@register.filter
def page_link(page, slug=None):
    if page is None:
        return None
    if page.content_type == 'topic':
        return build_topic_path(slug or page.topic_page.slug)
    elif page.content_type == 'message':
        return build_message_path(slug or page.message_page.topic.slug, page.message_page.position)
    return None

_SWITCH_LANGUAGE = {
    'tc': 'sc',
    'sc': 'tc',
}

@register.filter
def switch_language(current_url):
    resolved = resolve(current_url)
    new_url = reverse(resolved.url_name, kwargs=resolved.kwargs | { 'lang': _SWITCH_LANGUAGE[resolved.kwargs['lang']] })
    return new_url
