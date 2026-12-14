from django.http import HttpRequest, HttpResponse, HttpResponseForbidden

from .services.purge import purge_cache, purge_cache_if_needed


def purge_cache_view(request: HttpRequest) -> HttpResponse:
    if not request.user.is_authenticated:
        return HttpResponseForbidden()

    purge_cache()

    return HttpResponse('Purged')


def purge_cache_endpoint(_: HttpRequest) -> HttpResponse:
    purge_cache()

    return HttpResponse(status=204)


def purge_cache_if_needed_endpoint(_: HttpRequest) -> HttpResponse:
    purge_cache_if_needed()

    return HttpResponse(status=204)
