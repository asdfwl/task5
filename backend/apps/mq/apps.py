from django.apps import AppConfig


class MqConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.mq'

    def ready(self):
        from . import handlers  # noqa: F401
