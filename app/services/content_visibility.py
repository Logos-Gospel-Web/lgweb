from datetime import date

from django.utils import timezone

_last_check_date = timezone.localdate()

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
            publish__gt=start,
            publish__lte=end,
        ).exists():
            return True
    return False

def has_newly_visible_content(today: date | None = None):
    global _last_check_date

    today = today or timezone.localdate()
    if today <= _last_check_date:
        return False

    has_new = _has_content_published_between(_last_check_date, today)
    _last_check_date = today
    return has_new
