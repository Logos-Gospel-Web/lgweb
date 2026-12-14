from django.db.models import signals
from django.dispatch import receiver

from apps.content.models import Message
from apps.search.services import (
    delete_indexed_messages,
    index_messages,
    is_search_enabled,
)
from packages.core.events import messages_changed


@receiver(signals.post_save, sender=Message)
def message_post_save(sender, instance, raw=False, **kwargs):
    if raw:
        return
    index_messages([instance])


@receiver(signals.post_delete, sender=Message)
def message_post_delete(sender, instance, **kwargs):
    delete_indexed_messages([instance.id])


@receiver(messages_changed)
def messages_changed_handler(sender, ids=None, **kwargs):
    if not is_search_enabled():
        return
    ids = [id for id in ids if id]
    if not ids:
        return
    index_messages(sender.objects.filter(pk__in=ids))
