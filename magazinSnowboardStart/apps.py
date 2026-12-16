from django.apps import AppConfig


class MagazinsnowboardstartConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'magazinSnowboardStart'

    def ready(self):
        from . import signals
        return super().ready()
