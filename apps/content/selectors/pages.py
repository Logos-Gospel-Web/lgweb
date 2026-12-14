from django.db.models import Prefetch

from apps.content.models import Topic
from apps.content.services.messages import get_messages
from packages.core.lang import with_lang


def get_topic_by_slug(slug, lang, now, with_children=True):
    res = Topic.objects\
        .exclude(**{with_lang('title', lang): ''})

    if with_children:
        msgs = get_messages(lang, now, with_parent=False)
        res = res.prefetch_related(Prefetch('children', queryset=msgs))

    return res.get(slug=slug, enabled=True, publish__lte=now)


def get_message(slug, position, lang, now):
    return get_messages(lang, now)\
        .prefetch_related(
            Prefetch(
                'parent__children',
                queryset=get_messages(lang, now, with_parent=False))
        )\
        .get(parent__slug=slug, position=position)
