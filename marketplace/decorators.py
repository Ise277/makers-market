"""Authentication, group, and permission guards for protected views."""

from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied


def role_permission_required(group_name, permission):
    """Require login, group membership, and a concrete Django permission."""

    def decorator(view_func):
        @login_required
        @wraps(view_func)
        def wrapped(request, *args, **kwargs):
            in_group = request.user.groups.filter(name=group_name).exists()
            if not in_group or not request.user.has_perm(permission):
                raise PermissionDenied
            return view_func(request, *args, **kwargs)

        return wrapped

    return decorator


vendor_required = role_permission_required("Vendors", "marketplace.view_store")
buyer_required = role_permission_required("Buyers", "marketplace.view_product")
