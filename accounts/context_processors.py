from .roles import is_admin, is_power_user, role_name


def roles(request):
    # Adds these variables to EVERY template, like "user" is
    return {
        "is_admin_user": is_admin(request.user),
        "is_power_user": is_power_user(request.user),
        "role_name": role_name(request.user),
    }