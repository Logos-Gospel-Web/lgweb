from django.db.models import Prefetch

from apps.content.models import Topic
from apps.content.selectors.messages import get_messages
from packages.core.lang import localized_field_name


def get_topic_by_slug(slug, lang, now, with_messages=True):
    res = Topic.objects\
        .exclude(**{localized_field_name('title', lang): ''})

    if with_messages:
        msgs = get_messages(lang, now, require_visible_topic=False)
        res = res.prefetch_related(Prefetch('messages', queryset=msgs))

    return res.get(slug=slug, enabled=True, publish_date__lte=now)


def get_message(topic_slug, position, lang, now):
    return get_messages(lang, now)\
        .prefetch_related(
            Prefetch(
                'topic__messages',
                queryset=get_messages(lang, now, require_visible_topic=False))
        )\
        .get(topic__slug=topic_slug, position=position)
