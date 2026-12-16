from django.http import HttpRequest, HttpResponse
from django.shortcuts import render

from apps.content.services.author import format_author
from apps.content.services.messages import get_messages
from apps.content.selectors.pages import get_message
from packages.core.http.cache import use_cache
from packages.core.http.context import SiteContext, RouteNotFoundError, with_site_context, format_page_title
from packages.core.lang import Language


def build_breadcrumb(topic, menu, lang):
    from django.urls import reverse
    from django.utils.translation import gettext as _

    breadcrumb = [{'title': _('首頁'), 'url': reverse('home', args=(lang,))}]
    topic_item = {'title': topic.title[lang], 'url': reverse('topic', args=(lang, topic.slug))}
    for parent in menu:
        if parent.page is not None and parent.page.id == topic.id:
            break
        for child in parent.children.all():
            if child.page is not None and child.page.id == topic.id:
                breadcrumb.append({'title': parent.title[lang]})
                breadcrumb.append(topic_item)
                return breadcrumb

    breadcrumb.append(topic_item)
    return breadcrumb


def build_sidebar(topic):
    messages = topic.messages.all()
    if topic.use_blog_layout:
        messages = messages[::-1]

    return {
        'topic': topic,
        'messages': messages,
    }


@with_site_context()
@use_cache()
def message(request: HttpRequest, context: SiteContext, lang: Language, slug, number) -> HttpResponse:
    if len(number) == 2:
        try:
            position = int(number) - 1
        except ValueError:
            raise RouteNotFoundError()
    else:
        raise RouteNotFoundError()
    now = context.now
    message_obj = get_message(slug, position, lang, now)
    breadcrumb = build_breadcrumb(message_obj.topic, context.menu, lang)
    sidebar = build_sidebar(message_obj.topic)
    banner = message_obj.banner[lang]
    raw_author: str = message_obj.author[lang]
    author_format: str = message_obj.topic.message_author_format[lang]
    author = format_author(raw_author, author_format)
    return render(request, 'site/pages/message.html', {
        **context.to_dict(),
        'title': format_page_title(message_obj.title[lang]),
        'fonts': [banner.subset_font] if banner and banner.subset_font and not banner.hide_title else None,
        'message': message_obj,
        'author': author,
        'breadcrumb': breadcrumb,
        'sidebar': sidebar,
    })
