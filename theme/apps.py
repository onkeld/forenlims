from django.apps import AppConfig


class ThemeConfig(AppConfig):
    name = 'theme'
    menu_items = []
    def ready(self) -> None:
        pass
