from django.core.management.base import BaseCommand
from apps.ops.services.purge import purge_cache_if_needed


class Command(BaseCommand):
    help = "Purge the application cache if content became visible"

    def handle(self, *args, **options):
        purge_cache_if_needed()
