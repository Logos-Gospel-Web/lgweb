from apps.content.models import HomeBanner, Promotion
from apps.content.services.messages import get_messages
from packages.core.lang import Language


def get_home_banners(lang, now):
    return HomeBanner.objects\
        .with_topic()\
        .select_related('banner')\
        .select_related('target_page')\
        .filter(language=lang, publish__lte=now)


def get_latest_messages(lang: Language, now):
    return get_messages(lang, now).order_by('-publish')[:4]


def get_promotions(lang: Language, now):
    return Promotion.objects\
        .with_topic()\
        .filter(language=lang, publish__lte=now)
