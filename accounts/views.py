from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from shop.models import ItemView, Rating
from .forms import ProfileForm, RegisterForm


def register(request):
    # Someone already logged in doesn't need to register
    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()          # creates the User with a hashed password and log them in straight away
            login(request, user)        
            messages.success(request, f"Welcome, {user.username}! Your account was created.")
            return redirect("home")
    else:
        form = RegisterForm()

    return render(request, "accounts/register.html", {"form": form})


@login_required
def profile(request):
    # Profile + dashboard. Every query filters by request.user,so users only ever see their own activity.
    recent_views = []
    seen_items = set()
    for view in ItemView.objects.filter(user=request.user).select_related("item").order_by("-viewed_at"):
        if view.item_id not in seen_items:
            seen_items.add(view.item_id)
            recent_views.append(view)
        if len(recent_views) == 5:
            break
    recent_ratings = (
        Rating.objects.filter(user=request.user)
        .select_related("item")
        .order_by("-rated_at")[:5]
    )
    recent_orders = request.user.orders.all()[:5]   # Order is already newest first
    return render(request, "accounts/profile.html", {
        "recent_views": recent_views,
        "recent_ratings": recent_ratings,
        "recent_orders": recent_orders,
    })


@login_required
def profile_edit(request):
    if request.method == "POST":
        # instance=request.user edits this existing user instead of creating a new one
        form = ProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Your profile was updated.")
            return redirect("profile")
    else:
        form = ProfileForm(instance=request.user)

    return render(request, "accounts/profile_edit.html", {"form": form})