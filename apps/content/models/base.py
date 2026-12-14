from django.db import models
import ulid

from packages.core.events import cache_invalidation_requested
from packages.core.lang import LANGUAGES, localized_field_name


def _request_cache_invalidation(model):
    cache_invalidation_requested.send(sender=model)


class CacheInvalidationQuerySet(models.QuerySet):
    def update(self, *args, **kwargs):
        result = super().update(*args, **kwargs)
        _request_cache_invalidation(self.model)
        return result

    def delete(self, *args, **kwargs):
        result = super().delete(*args, **kwargs)
        _request_cache_invalidation(self.model)
        return result

    def bulk_create(self, *args, **kwargs):
        result = super().bulk_create(*args, **kwargs)
        _request_cache_invalidation(self.model)
        return result

    def bulk_update(self, *args, **kwargs):
        result = super().bulk_update(*args, **kwargs)
        _request_cache_invalidation(self.model)
        return result


class CacheInvalidationModel(models.Model):
    objects = CacheInvalidationQuerySet.as_manager()

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        _request_cache_invalidation(self.__class__)

    def delete(self, *args, **kwargs):
        super().delete(*args, **kwargs)
        _request_cache_invalidation(self.__class__)


def make_id():
    return ulid.new().str


def make_id_field():
    return models.CharField(max_length=26, primary_key=True, default=make_id, editable=False)


def format_multilingual(self, field: str):
    return ' / '.join((getattr(self, localized_field_name(field, lang)) or f'<empty>' for lang in LANGUAGES))


def model(*, multilingual: list[str] = [], base: type[models.Model] = CacheInvalidationModel):
    def add_multilingual_field(Cls, field):
        def getter(self):
            return {lang: getattr(self, localized_field_name(field, lang)) for lang in LANGUAGES}

        definition = getattr(Cls, field)
        if not callable(definition):
            raise Exception('multilingual field must be callable')
        for lang in LANGUAGES:
            name = localized_field_name(field, lang)
            setattr(Cls, name, definition(lang))
        setattr(Cls, field, property(getter))

    def decorator(Cls):
        for field in multilingual:
            add_multilingual_field(Cls, field)
        dt = dict(Cls.__dict__)
        dt.pop('__dict__')
        Copied = type(Cls.__name__, (base,), dt)
        return Copied

    return decorator


class WithPageRelationsQuerySet(CacheInvalidationQuerySet):
    page_field: str | None = None

    def select_topic_relations(self):
        return self\
            .select_related(f'{self.page_field}__message_page__topic')\
            .select_related(f'{self.page_field}__topic_page')
