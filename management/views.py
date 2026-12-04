from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied
from django.shortcuts import render

from accounts.roles import is_admin, is_power_user, role_name
from shop.models import Category, Item, ItemView, SearchTerm


@login_required          #  check if logged, If not go to login page
def dashboard(request):
    # 2nd check: right role? If not → 403 Forbidden
    if not is_power_user(request.user):
        raise PermissionDenied
    return render(request, "management/dashboard.html", {
        "item_count": Item.objects.count(),
        "category_count": Category.objects.count(),
        "view_count": ItemView.objects.count(),
        "search_count": SearchTerm.objects.count(),
        "user_count": User.objects.count(),
    })


@login_required
def user_list(request):
    # Admins only
    if not is_admin(request.user):
        raise PermissionDenied
    users = User.objects.order_by("username")
    # Pair each user with their role name for the table
    rows = [(u, role_name(u)) for u in users]
    return render(request, "management/user_list.html", {"rows": rows})