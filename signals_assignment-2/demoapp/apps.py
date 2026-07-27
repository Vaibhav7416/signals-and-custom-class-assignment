from django.apps import AppConfig


class DemoappConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'demoapp'

    def ready(self):
        # Connect the signal receivers when Django starts.
        from . import signals  # noqa: F401
