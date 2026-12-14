from django.http import HttpRequest, HttpResponse
from django.shortcuts import render

from packages.core.lang import Language
from packages.core.http.context import SiteContext, with_site_context

@with_site_context()
def error400(request: HttpRequest, context: SiteContext, lang: Language) -> HttpResponse:
    return render(request, 'site/pages/error400.html', {
        **context.to_dict(),
    }, status=400)

@with_site_context()
def error404(request: HttpRequest, context: SiteContext, lang: Language) -> HttpResponse:
    return render(request, 'site/pages/error404.html', {
        **context.to_dict(),
    }, status=404)
