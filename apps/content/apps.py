from django.apps import AppConfig


class ContentConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.content'
    label = 'app'

    def ready(self):
        from apps.content.services.content_visibility import check_and_advance_visibility_watermark
        from apps.content.services.menu import get_menu
        from apps.ops.services.purge import register_visibility_checker
        from packages.core.http.context import register_menu_provider

        register_menu_provider(get_menu)
        register_visibility_checker(check_and_advance_visibility_watermark)
        import apps.content.signals  # noqa: F401
