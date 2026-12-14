from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.utils.translation import gettext as _

from apps.content.selectors.home import (
    get_home_banners,
    get_latest_messages,
    get_promotions,
)
from packages.core.http.cache import use_cache
from packages.core.http.context import SiteContext, with_site_context, format_page_title
from packages.core.lang import Language


@with_site_context()
@use_cache()
def home(request: HttpRequest, context: SiteContext, lang: Language) -> HttpResponse:
    banners = get_home_banners(lang, context.now)
    return render(request, 'site/pages/home.html', {
        **context.to_dict(),
        'title': format_page_title(_('首頁')),
        'banners': banners,
        'fonts': set((b.banner.subset_font for b in banners if b.banner.subset_font and not b.banner.hide_title)),
        'latest_messages': get_latest_messages(lang, context.now),
        'promotions': get_promotions(lang, context.now),
    })
