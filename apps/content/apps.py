from django.apps import AppConfig


class ContentConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.content'
    label = 'app'

    def ready(self):
        from apps.content.services.content_visibility import has_newly_visible_content
        from apps.content.services.menu import get_menu
        from apps.ops.services.purge import register_content_checker
        from packages.core.http.context import register_menu_provider

        register_menu_provider(get_menu)
        register_content_checker(has_newly_visible_content)
        import apps.content.signals  # noqa: F401
