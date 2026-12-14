from django.apps import AppConfig

class Config(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'app'

    def ready(self):
        from packages.core.http.context import register_menu_provider
        from app.services.menu import get_menu
        register_menu_provider(get_menu)
        import app.signals
