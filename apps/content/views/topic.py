from django.shortcuts import render
from django.db.models import Prefetch
from django.http import HttpRequest

from apps.content.models import Topic
from apps.content.selectors.pages import get_topic_by_slug
from apps.content.services.messages import get_messages
from packages.core.http.cache import use_cache
from packages.core.http.context import RequestContext, with_context, make_title
from packages.core.lang import Language, with_lang


@with_context()
@use_cache()
def topic(request: HttpRequest, context: RequestContext, lang: Language, slug):
    page = get_topic_by_slug(slug, lang, context.now)
    template = 'blog.html' if page.is_blog else 'topic.html'
    children = page.children.all()
    has_audio = next((True for x in children if x.audio[lang] or x.audio_all), False)

    sidebar = None
    if page.is_blog:
        sidebar = {
            'topic': page,
            'children': children[::-1],
        }
    banner = page.banner[lang]
    return render(request, f'site/pages/{template}', {
        **context.asdict(),
        'title': make_title(page.title[lang]),
        'fonts': [banner.subfont] if banner and banner.subfont and not banner.hide_title else None,
        'topic': page,
        'author_label': page.message_author_label[lang],
        'has_audio': has_audio,
        'sidebar': sidebar,
        'topic_children': children,
    })
