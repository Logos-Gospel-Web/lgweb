from apps.content.models import HomeBanner, Promotion
from apps.content.selectors.messages import get_messages
from packages.core.lang import Language


def get_home_banners(lang, now):
    return HomeBanner.objects\
        .select_topic_relations()\
        .select_related('banner')\
        .select_related('page')\
        .filter(site_language_id=lang, publish_date__lte=now)


def get_latest_messages(lang: Language, now):
    return get_messages(lang, now).order_by('-publish_date')[:4]


def get_promotions(lang: Language, now):
    return Promotion.objects\
        .select_topic_relations()\
        .filter(site_language_id=lang, publish_date__lte=now)
