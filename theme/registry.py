# admin_portal/registry.py
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

from django.contrib.auth.models import AnonymousUser
from django.utils.translation import gettext as _


@dataclass
class NavigationMenuItem:
    label: str
    url_name: str
    permission: str | None = None
    requires_privilege: bool = False
    section: str = _('General')
    icon: str = 'circle'
    order: int = 100


class NavigationMenuRegistry:
    name = _('Navigation Menu Registry')

    def __init__(self) -> None:
        self._items: list[NavigationMenuItem] = []

    def register(self, **kwargs: object) -> None:
        self._items.append(NavigationMenuItem(**kwargs))

    def get_items_for_user(self, user: object) -> Dict[
        str, List[NavigationMenuItem]
        ]:
        if isinstance(user, AnonymousUser):
            return {}

        visible = [
            item for item in self._items
                if item.permission is None or user.has_perm(item.permission)
        ]
        sections = {}
        for item in sorted(visible, key=lambda x: x.order):
            section = item.section
            if section not in sections:
                sections[section] = []
            sections[section].append(item)
        return sections
    def get_flat_items_for_user(self, user: object) -> List[
        NavigationMenuItem
        ]:
        if isinstance(user, AnonymousUser):
            return []

        filtered = [
            item for item in self._items
            if item.permission is None or user.has_perm(item.permission)
        ]
        return sorted(filtered, key=lambda x: x.order)
navigation_menu = NavigationMenuRegistry()
