# roles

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