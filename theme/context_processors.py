# admin_portal/context_processors.py
from django.http import HttpRequest

from theme.registry import navigation_menu


def navigation_menu_items(request: HttpRequest) -> dict[str, object]:
    return {
        'navigation_menu_items': navigation_menu.get_items_for_user(
            request.user),
    }
