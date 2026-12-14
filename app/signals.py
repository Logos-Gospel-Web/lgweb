import os
from pathlib import Path
from django.core.files.uploadedfile import TemporaryUploadedFile, UploadedFile
from django.db.models import signals
from django.dispatch import receiver
from .models import Banner, Message
from .services.meilisearch import is_meili_enabled, meili_delete_messages, meili_update_messages
from .services.purge import purge_cache
from packages.core.events import cache_invalidation_requested, messages_changed
from packages.core.random_string import random_string
from packages.infrastructure.subfont import make_subfont

@receiver(cache_invalidation_requested)
def cache_invalidation_requested_handler(sender, **kwargs):
    purge_cache()

@receiver(messages_changed)
def messages_changed_handler(sender, ids=None, **kwargs):
    if not is_meili_enabled():
        return
    ids = [id for id in ids if id]
    if not ids:
        return
    meili_update_messages(sender.objects.filter(pk__in=ids))

@receiver(signals.post_save, sender=Message)
def message_post_save(sender, instance, raw=False, **kwargs):
    if raw:
        return
    meili_update_messages([instance])

@receiver(signals.post_delete, sender=Message)
def message_post_delete(sender, instance, **kwargs):
    meili_delete_messages([instance.id])

@receiver(signals.pre_save, sender=Banner)
def banner_pre_save(sender, instance, **kwargs):
    if instance.font:
        if not isinstance(instance.font.file, UploadedFile):
            return

        if instance.subfont:
            instance.subfont.delete(save=False)

        font_file: UploadedFile = instance.font.file # TemporaryUploadedFile
        subfont_name = random_string() + Path(instance.font.name).suffix
        subfont_file = TemporaryUploadedFile(subfont_name, font_file.content_type, 0, font_file.charset, font_file.content_type_extra)
        make_subfont(font_file.file.name, subfont_file.file.name, instance.title)
        subfont_file.size = os.path.getsize(subfont_file.file.name)
        instance.subfont.name = subfont_name
        instance.subfont.file = subfont_file
        instance.subfont._committed = False
    elif instance.subfont:
        instance.subfont.delete(save=False)
