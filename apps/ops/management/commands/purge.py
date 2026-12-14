from django.core.management.base import BaseCommand
from apps.ops.services.purge import purge_cache


class Command(BaseCommand):
    help = "Purge the application cache"

    def handle(self, *args, **options):
        purge_cache()
