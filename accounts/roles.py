# roles

from django.contrib.auth.models import Group

POWER_USERS = "Power Users"   # the Group name


def is_admin(user):
    return user.is_authenticated and user.is_staff


def is_power_user(user):
    # Admins can do everything Power Users can
    return user.is_authenticated and (
        user.is_staff or user.groups.filter(name=POWER_USERS).exists()
    )


def role_name(user):
    if is_admin(user):
        return "Admin"
    if is_power_user(user):
        return "Power User"
    return "User"


def role_code(user):
    if user.is_staff:
        return "admin"
    if user.groups.filter(name=POWER_USERS).exists():
        return "power"
    return "user"


def set_role(user, role):
    group, _ = Group.objects.get_or_create(name=POWER_USERS)
    user.is_staff = role == "admin"
    user.save()
    if role == "power":
        user.groups.add(group)
    else:
        user.groups.remove(group)
