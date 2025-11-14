from django.apps import AppConfig


class MarriageConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'marriage'
    def ready(self):
        # import signals to register handlers
        try:
            import marriage.signals  # noqa: F401
        except Exception:
            pass
