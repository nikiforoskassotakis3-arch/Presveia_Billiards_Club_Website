from datetime import date, timedelta

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied
from django.db.models import Avg, Count, F, ProtectedError, Q, Sum
from django.db.models.functions import TruncDate
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify

from accounts.roles import is_admin, is_power_user, role_name, set_role
from shop.models import Category, Item, ItemView, OrderItem, SearchTerm, Tournament
from .forms import CategoryForm, ItemForm, TournamentForm, UserCreateForm, UserEditForm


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


# add/edit/delete items with images, categories and users

def check_power_user(request):
    if not is_power_user(request.user):
        raise PermissionDenied


def check_admin(request):
    if not is_admin(request.user):
        raise PermissionDenied


def unique_slug(model, name, exclude_id=None):
    base = slugify(name) or "item"
    slug = base
    number = 2
    while model.objects.filter(slug=slug).exclude(id=exclude_id).exists():
        slug = f"{base}-{number}"
        number += 1
    return slug


@login_required
def item_list(request):
    check_power_user(request)
    items = Item.objects.select_related("category").order_by("name")
    return render(request, "management/item_list.html", {"items": items})


@login_required
def item_form(request, item_id=None):
    check_power_user(request)
    item = get_object_or_404(Item, id=item_id) if item_id else None
    form = ItemForm(request.POST or None, request.FILES or None, instance=item)
    if request.method == "POST" and form.is_valid():
        item = form.save(commit=False)
        item.slug = unique_slug(Item, item.name, item.id)
        item.save()
        messages.success(request, f"{item.name} was saved.")
        return redirect("manage_items")
    return render(request, "management/form.html", {
        "form": form,
        "title": "Edit product" if item_id else "Add product",
        "section": "Products",
        "back_url": reverse("manage_items"),
    })


@login_required
def item_delete(request, item_id):
    check_power_user(request)
    item = get_object_or_404(Item, id=item_id)
    if request.method == "POST":
        item.delete()
        messages.success(request, f"{item.name} was deleted.")
        return redirect("manage_items")
    return render(request, "management/confirm_delete.html", {
        "object": item,
        "section": "Products",
        "back_url": reverse("manage_items"),
    })


@login_required
def category_list(request):
    check_power_user(request)
    categories = (
        Category.objects.select_related("parent")
        .annotate(item_count=Count("items"))
        .order_by("parent__name", "name")
    )
    return render(request, "management/category_list.html", {"categories": categories})


@login_required
def category_form(request, category_id=None):
    check_power_user(request)
    category = get_object_or_404(Category, id=category_id) if category_id else None
    form = CategoryForm(request.POST or None, instance=category)
    if request.method == "POST" and form.is_valid():
        category = form.save(commit=False)
        category.slug = unique_slug(Category, category.name, category.id)
        category.save()
        messages.success(request, f"{category.name} was saved.")
        return redirect("manage_categories")
    return render(request, "management/form.html", {
        "form": form,
        "title": "Edit category" if category_id else "Add category",
        "section": "Categories",
        "back_url": reverse("manage_categories"),
    })


@login_required
def category_delete(request, category_id):
    check_power_user(request)
    category = get_object_or_404(Category, id=category_id)
    if request.method == "POST":
        try:
            category.delete()
            messages.success(request, f"{category.name} was deleted.")
        except ProtectedError:
            messages.error(request, f"{category.name} still has products. Move or delete them first.")
        return redirect("manage_categories")
    return render(request, "management/confirm_delete.html", {
        "object": category,
        "section": "Categories",
        "back_url": reverse("manage_categories"),
    })


@login_required
def user_form(request, user_id=None):
    check_admin(request)
    edit_user = get_object_or_404(User, id=user_id) if user_id else None
    if edit_user:
        form = UserEditForm(request.POST or None, instance=edit_user)
        if edit_user == request.user:
            form.fields["role"].disabled = True
            form.fields["role"].help_text = "You cannot change your own role."
    else:
        form = UserCreateForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        saved_user = form.save()
        set_role(saved_user, form.cleaned_data["role"])
        messages.success(request, f"{saved_user.username} was saved.")
        return redirect("user_list")
    return render(request, "management/form.html", {
        "form": form,
        "title": "Edit user" if user_id else "Add user",
        "section": "Users",
        "back_url": reverse("user_list"),
    })


@login_required
def user_delete(request, user_id):
    check_admin(request)
    delete_user = get_object_or_404(User, id=user_id)
    if delete_user == request.user:
        messages.error(request, "You cannot delete your own account.")
        return redirect("user_list")
    if request.method == "POST":
        delete_user.delete()
        messages.success(request, f"{delete_user.username} was deleted.")
        return redirect("user_list")
    return render(request, "management/confirm_delete.html", {
        "object": delete_user,
        "section": "Users",
        "back_url": reverse("user_list"),
    })


@login_required
def tournament_manage_list(request):
    check_power_user(request)
    tournaments = Tournament.objects.annotate(players=Count("entries")).order_by("-date")
    return render(request, "management/tournament_list.html", {"tournaments": tournaments})


@login_required
def tournament_form(request, tournament_id=None):
    check_power_user(request)
    tournament = get_object_or_404(Tournament, id=tournament_id) if tournament_id else None
    form = TournamentForm(request.POST or None, instance=tournament)
    if request.method == "POST" and form.is_valid():
        tournament = form.save()
        messages.success(request, f"{tournament.name} was saved.")
        return redirect("manage_tournaments")
    return render(request, "management/form.html", {
        "form": form,
        "title": "Edit tournament" if tournament_id else "Add tournament",
        "section": "Tournaments",
        "back_url": reverse("manage_tournaments"),
    })


@login_required
def tournament_delete(request, tournament_id):
    check_power_user(request)
    tournament = get_object_or_404(Tournament, id=tournament_id)
    if request.method == "POST":
        tournament.delete()
        messages.success(request, f"{tournament.name} was deleted.")
        return redirect("manage_tournaments")
    return render(request, "management/confirm_delete.html", {
        "object": tournament,
        "section": "Tournaments",
        "back_url": reverse("manage_tournaments"),
    })


# Analytics dashboard (admins only)

def read_date(text, default):
    try:
        return date.fromisoformat(text)
    except (TypeError, ValueError):
        return default


@login_required
def analytics(request):
    check_admin(request)
    today = timezone.localdate()
    return render(request, "management/analytics.html", {
        "categories": Category.objects.filter(parent__isnull=True).order_by("name"),
        "start": today - timedelta(days=29),
        "end": today,
    })


@login_required
def analytics_data(request):
    check_admin(request)
    today = timezone.localdate()
    start = read_date(request.GET.get("start"), today - timedelta(days=29))
    end = read_date(request.GET.get("end"), today)
    category_id = request.GET.get("category", "")

    # Order lines, views and ratings inside the chosen dates
    lines = OrderItem.objects.filter(order__created_at__date__range=(start, end))
    views = ItemView.objects.filter(viewed_at__date__range=(start, end))
    items = Item.objects.filter(ratings__rated_at__date__range=(start, end))

    # Category filter: the category itself or its sub-categories
    if category_id.isdigit():
        lines = lines.filter(Q(item__category_id=category_id) | Q(item__category__parent_id=category_id))
        views = views.filter(Q(item__category_id=category_id) | Q(item__category__parent_id=category_id))
        items = items.filter(Q(category_id=category_id) | Q(category__parent_id=category_id))

    line_total = F("price") * F("quantity")

    # 1. Total orders and revenue
    totals = lines.aggregate(orders=Count("order", distinct=True), revenue=Sum(line_total))

    # 1b. Revenue per day (database groups the lines by day)
    per_day = (
        lines.annotate(day=TruncDate("order__created_at"))
        .values("day")
        .annotate(revenue=Sum(line_total))
    )
    revenue_by_day = {row["day"]: float(row["revenue"]) for row in per_day}
    days = [start + timedelta(days=n) for n in range((end - start).days + 1)]

    # 2. Top 5 best-selling items
    best_sellers = lines.values("name").annotate(sold=Sum("quantity")).order_by("-sold")[:5]

    # 3. Top 5 highest-rated items
    top_rated = items.annotate(average=Avg("ratings__score")).order_by("-average", "name")[:5]

    # 4. Most viewed categories
    top_categories = views.values("item__category__name").annotate(total=Count("id")).order_by("-total")[:5]

    return JsonResponse({
        "orders": totals["orders"],
        "revenue": float(totals["revenue"] or 0),
        "days": [d.strftime("%d/%m") for d in days],
        "revenue_per_day": [revenue_by_day.get(d, 0) for d in days],
        "best_sellers": {"labels": [r["name"] for r in best_sellers], "values": [r["sold"] for r in best_sellers]},
        "top_rated": {"labels": [i.name for i in top_rated], "values": [round(i.average, 1) for i in top_rated]},
        "top_categories": {"labels": [r["item__category__name"] for r in top_categories], "values": [r["total"] for r in top_categories]},
    })
