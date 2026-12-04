"""Keep the two application roles aligned with Django model permissions."""

from django.contrib.auth.models import Group, Permission
from django.db.models.signals import post_migrate
from django.dispatch import receiver

ROLE_PERMISSIONS = {
    "Buyers": (
        "view_store",
        "view_product",
        "add_order",
        "view_order",
        "add_review",
        "change_review",
        "delete_review",
        "view_review",
    ),
    "Vendors": (
        "add_store",
        "change_store",
        "delete_store",
        "view_store",
        "add_product",
        "change_product",
        "delete_product",
        "view_product",
        "view_review",
    ),
}


@receiver(post_migrate)
def configure_roles(sender, **kwargs):
    if sender.name != "marketplace":
        return
    for group_name, codenames in ROLE_PERMISSIONS.items():
        group, _ = Group.objects.get_or_create(name=group_name)
        permissions = Permission.objects.filter(
            content_type__app_label="marketplace",
            codename__in=codenames,
        )
        group.permissions.set(permissions)
