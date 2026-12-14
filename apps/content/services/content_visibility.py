from datetime import date

from django.utils import timezone

_visibility_watermark = timezone.localdate()

def _tracked_models():
    from ..models import Page, HomeBanner, Promotion, ParentMenuItem, ChildMenuItem
    return (
        (Page, { 'enabled': True }),
        (HomeBanner, {}),
        (Promotion, {}),
        (ParentMenuItem, { 'enabled': True }),
        (ChildMenuItem, { 'enabled': True }),
    )

def _has_content_published_between(start: date, end: date):
    for model, filters in _tracked_models():
        if model.objects.filter(
            **filters,
            publish_date__gt=start,
            publish_date__lte=end,
        ).exists():
            return True
    return False

def check_and_advance_visibility_watermark(as_of: date | None = None):
    global _visibility_watermark

    as_of = as_of or timezone.localdate()
    if as_of <= _visibility_watermark:
        return False

    has_new = _has_content_published_between(_visibility_watermark, as_of)
    _visibility_watermark = as_of
    return has_new
