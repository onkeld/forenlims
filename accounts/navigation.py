# accounts/navigation.py
from django.utils.translation import gettext as _

from theme.registry import navigation_menu

navigation_menu.register(
    label=_('User Management'),
    url_name='accounts_admin:admin_user_list',
    permission='accounts.view_customuser',
    section=_('Administration'),
    icon='users',
    order=10,
)
