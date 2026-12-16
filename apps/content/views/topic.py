from django.shortcuts import render
from django.http import HttpRequest

from apps.content.selectors.pages import get_topic_by_slug
from packages.core.http.cache import use_cache
from packages.core.http.context import SiteContext, with_site_context, format_page_title
from packages.core.lang import Language


@with_site_context()
@use_cache()
def topic(request: HttpRequest, context: SiteContext, lang: Language, slug):
    topic_obj = get_topic_by_slug(slug, lang, context.now)
    template_name = 'blog.html' if topic_obj.use_blog_layout else 'topic.html'
    messages = topic_obj.messages.all()
    has_audio = next((True for x in messages if x.audio[lang] or x.audio_shared), False)

    sidebar = None
    if topic_obj.use_blog_layout:
        sidebar = {
            'topic': topic_obj,
            'messages': messages[::-1],
        }
    banner = topic_obj.banner[lang]
    return render(request, f'site/pages/{template_name}', {
        **context.to_dict(),
        'title': format_page_title(topic_obj.title[lang]),
        'fonts': [banner.subset_font] if banner and banner.subset_font and not banner.hide_title else None,
        'topic': topic_obj,
        'author_label': topic_obj.message_author_label[lang],
        'has_audio': has_audio,
        'sidebar': sidebar,
        'topic_messages': messages,
    })
