from django.apps import AppConfig


class ApiConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'api'
    verbose_name = "Основные справочники"

    def ready(self):
        from api import signals  # noqa: F401
