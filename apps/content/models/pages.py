from django.db import models

from packages.core.events import messages_changed
from .base import (
    CacheInvalidationQuerySet,
    make_id_field,
    model,
    print_multilingual,
)


@model(multilingual=['title', 'author', 'banner'])
class Page:
    class Meta:
        db_table = 'page'
    id = make_id_field()
    type = models.TextField('Type', choices=[(x, x.title()) for x in ('message', 'topic')])
    enabled = models.BooleanField('Enabled', default=True)
    publish = models.DateField('Publish at', blank=True, null=True)
    title = lambda _: models.TextField('Title', blank=True)
    author = lambda _: models.TextField('Author', blank=True)
    banner = lambda lang: models.ForeignKey('Banner', verbose_name='Banner', related_name=f'page_{lang}_set', blank=True, null=True, on_delete=models.SET_NULL)

    def __str__(self):
        return f'({self.type.title()}) {print_multilingual(self, "title")}'


class MessageQuerySet(CacheInvalidationQuerySet):
    def update(self, *args, **kwargs):
        ids = list(self.values_list('pk', flat=True))
        result = super().update(*args, **kwargs)
        messages_changed.send(sender=self.model, ids=ids)
        return result


@model(multilingual=['prefix', 'document', 'audio', 'content'], base=Page)
class Message:
    objects = MessageQuerySet.as_manager()

    class Meta:
        db_table = 'message'
        ordering = ['parent', 'position']
        constraints = [
            models.UniqueConstraint(
                fields=['parent', 'position'],
                name='app_message_unique_parent_position',
            ),
        ]

    position = models.PositiveSmallIntegerField()
    parent = models.ForeignKey('Topic', on_delete=models.CASCADE, related_name='children')
    audio_all = models.FileField('Audio (All)', upload_to='message/audio/', blank=True)
    prefix = lambda _: models.TextField('Prefix', blank=True)
    document = lambda _: models.FileField('Document', upload_to='message/document/', blank=True)
    audio = lambda _: models.FileField('Audio', upload_to='message/audio/', blank=True)
    content = lambda _: models.TextField('Content', blank=True)

    def __str__(self):
        return print_multilingual(self, 'title')

    def display_prefix(self, lang):
        return self.prefix[lang] or str(self.position + 1).zfill(2)

    def full_title(self, lang):
        return self.display_prefix(lang) + ' ' + self.title[lang]

    def is_new(self, now):
        return self.publish is not None and now.year == self.publish.year and now.month == self.publish.month


@model(multilingual=['message_author_label', 'message_author_format', 'end_msg', 'description'], base=Page)
class Topic:
    class Meta:
        db_table = 'topic'
    is_blog = models.BooleanField('Blog layout')
    slug = models.SlugField('Slug', unique=True)
    message_author_label = lambda _: models.TextField('Message author label', blank=True)
    message_author_format = lambda _: models.TextField('Message author format', blank=True)
    end_msg = lambda _: models.TextField('"End" message', blank=True)
    description = lambda _: models.TextField('Description', blank=True)

    def __str__(self):
        return print_multilingual(self, 'title')
