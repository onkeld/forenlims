# accounts/apps.py
from django.apps import AppConfig


class AccountsConfig(AppConfig):
    name = 'accounts'

    def ready(self) -> None:
        from . import navigation  # noqa: F401, PLC0415
