from django.apps import AppConfig

class AdmissionsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'admissions'

    def ready(self):
        # import signals
        try:
            import admissions.signals  # noqa: F401
        except Exception:
            pass
