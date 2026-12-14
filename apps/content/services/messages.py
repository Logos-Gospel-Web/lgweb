from packages.core.lang import localized_field_name
from ..models import Message

def get_messages(lang, now, require_visible_topic=True):
    res = Message.objects\
            .filter(enabled=True, publish_date__lte=now)\
            .exclude(**{ localized_field_name('title', lang): '' })

    if require_visible_topic:
        return res.select_related('topic')\
            .filter(topic__enabled=True, topic__publish_date__lte=now)\
            .exclude(**{ localized_field_name('topic__title', lang): '' })

    return res
