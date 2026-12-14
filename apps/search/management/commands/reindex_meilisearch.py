from django.core.management.base import BaseCommand
from apps.content.models import Message
from apps.search.services import index_messages


class Command(BaseCommand):
    help = "Update all messages on meilisearch"

    def handle(self, *args, **options):
        index_messages(Message.objects.all())
