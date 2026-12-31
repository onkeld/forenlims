import pytest
from auditlog.models import LogEntry
from django.urls import reverse
from faker import Faker

from accounts.models import CustomUser
from accounts.tests.factories import (
    CustomUserFactory,
    SuperUserFactory,
)

fake = Faker()

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def admin_user_list_url() -> str:
    return reverse('accounts_admin:admin_user_list')

def admin_user_create_url() -> str:
    return reverse('accounts_admin:admin_user_create')

def admin_user_edit_url(edit_user) -> str:
    return reverse('accounts_admin:admin_user_edit', kwargs={'pk':
                                                            edit_user.pk})

def admin_user_toggle_active_url(edit_user) -> str:
    return reverse('accounts_admin:admin_user_toggle_active',
                   kwargs={'pk': edit_user.pk})

@pytest.mark.django_db
class TestAuditFunctionality:
    """
    Functional tests for audit log in CustomUser model.
    Test basic audit log functionality for user creation, update, and deletion.
    """

    def test_auditlog_entry_on_user_creation(self) -> None:
        """Creating a CustomUser should create an audit log entry."""
        user = CustomUser.objects.create_user(
            email=fake.company_email(),
            password='securepass123',
            first_name=fake.first_name(),
            last_name=fake.last_name(),
            )
        # Check that an audit log entry was created
        log_entries = LogEntry.objects.get_for_object(user)
        assert log_entries.exists(), (
            'Audit log entry should exist for user creation.'
        )
        assert log_entries.count() == 1, (
            'There should be exactly one audit log entry for user creation.'
        )

    def test_auditlog_entry_on_user_update(self) -> None:
        """Updating a CustomUser should create an audit log entry."""
        user = CustomUserFactory()
        original_first_name = user.first_name
        user.first_name = fake.unique.first_name()
        user.save()
        # Check that an audit log entry was created for the update
        log_entries = LogEntry.objects.get_for_object(user)
        assert log_entries.exists(), (
            'Audit log entry should exist for user update.'
        )
        # Check that the latest log entry reflects the update
        latest_log_entry = log_entries.latest('timestamp')
        assert latest_log_entry.action == LogEntry.Action.UPDATE, (
            'The latest log entry should be an update action.'
        )
        assert latest_log_entry.changes['first_name'] == [
            original_first_name, user.first_name
            ], (
            'The changes should reflect the first name update.'
        )
    def test_auditlog_entry_on_user_deletion(self) -> None:
        """Deleting a CustomUser should create an audit log entry."""
        user = CustomUserFactory()
        user_id = user.id
        user.delete()
        # Check that an audit log entry was created for the deletion
        log_entries = LogEntry.objects.filter(object_id=user_id,
                                               content_type__model='customuser')
        assert log_entries.exists(), (
            'Audit log entry should exist for user deletion.'
        )
        latest_log_entry = log_entries.latest('timestamp')
        assert latest_log_entry.action == LogEntry.Action.DELETE, (
            'The latest log entry should be a delete action.'
        )


@pytest.mark.django_db
class TestAuditLogIntegration:
    """
    Integration tests for audit log in CustomUser model.
    Test audit log functionality different actors.
    """

    def test_auditlog_entry_for_staff_user(self, client) -> None:
        """
        User creation by authorized user should create an audit log entry
        with correct actor,
        """
        admin_user = SuperUserFactory()
        client.force_login(admin_user)
        client.post(
            admin_user_create_url(), {
                'email': fake.company_email(),
                'first_name': fake.first_name(),
                'last_name': fake.last_name(),
                'is_active': True,
                'is_staff': False,
                'is_superuser': False,
            },
            print(type(fake))
        )
