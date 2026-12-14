from django.db.models import signals
from django.dispatch import receiver

from apps.content.models import Message
from apps.search.services import (
    is_meili_enabled,
    meili_delete_messages,
    meili_update_messages,
)
from packages.core.events import messages_changed


@receiver(signals.post_save, sender=Message)
def message_post_save(sender, instance, raw=False, **kwargs):
    if raw:
        return
    meili_update_messages([instance])


@receiver(signals.post_delete, sender=Message)
def message_post_delete(sender, instance, **kwargs):
    meili_delete_messages([instance.id])


@receiver(messages_changed)
def messages_changed_handler(sender, ids=None, **kwargs):
    if not is_meili_enabled():
        return
    ids = [id for id in ids if id]
    if not ids:
        return
    meili_update_messages(sender.objects.filter(pk__in=ids))
