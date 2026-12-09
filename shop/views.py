from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Avg, Count, F, Q
from django.http import JsonResponse
from django.shortcuts import render, get_object_or_404, redirect
from django.utils import timezone
from django.views.decorators.http import require_POST
from .models import Category, Item, ItemView, SearchTerm, Order, OrderItem, Rating, Tournament, TournamentEntry


def recommend_items(user, limit=4):
    """Items from the categories the user viewed or rated, best-rated first,
    without the items the user has already viewed."""
    if not user.is_authenticated:
        return []
    viewed_ids = ItemView.objects.filter(user=user).values_list("item_id", flat=True)
    rated_ids = Rating.objects.filter(user=user).values_list("item_id", flat=True)
    category_ids = Item.objects.filter(
        Q(id__in=viewed_ids) | Q(id__in=rated_ids)
    ).values_list("category_id", flat=True)

    # annotate: the database adds the average rating and the number of views to each item
    items = (
        Item.objects.filter(category_id__in=category_ids)
        .exclude(id__in=viewed_ids)
        .annotate(avg_rating=Avg("ratings__score"), view_count=Count("views", distinct=True))
        .order_by(F("avg_rating").desc(nulls_last=True), "-view_count", "name")
    )
    return items[:limit]


def home(request):
    return render(request, "shop/home.html", {
        "recommended": recommend_items(request.user),
    })


def category_list(request):
    # Only top-level categories, no parent
    categories = Category.objects.filter(parent__isnull=True).order_by("name")
    # The dictionary is the "context": it sends the data to the template
    return render(request, "shop/category_list.html", {"categories": categories})


def category_detail(request, slug):
    # get_object_or_404: if no category has that slug, show "404 Not Found" instead of crashing
    category = get_object_or_404(Category, slug=slug)
    subcategories = category.children.all().order_by("name")
    items = category.items.all().order_by("name")
    return render(request, "shop/category_detail.html", {
        "category": category,
        "subcategories": subcategories,
        "items": items,
    })


def item_detail(request, slug):
    item = get_object_or_404(Item, slug=slug)
    # Record this visit. is_authenticated = True only for logged-in users.
    ItemView.objects.create(
        item=item,
        user=request.user if request.user.is_authenticated else None,
    )
    # Average score and number of ratings, calculated by the database
    stats = item.ratings.aggregate(average=Avg("score"), count=Count("id"))
    # The logged-in user's own rating, if they rated this item already
    your_score = None
    if request.user.is_authenticated:
        your_rating = item.ratings.filter(user=request.user).first()
        if your_rating:
            your_score = your_rating.score
    return render(request, "shop/item_detail.html", {
        "item": item,
        "average": stats["average"],
        "count": stats["count"],
        "your_score": your_score,
        "stars": [1, 2, 3, 4, 5],
        "recommended": recommend_items(request.user),
    })

def to_decimal(text):
    # Turns "150" into Decimal("150"). Returns None if the box was empty or not a number.
    try:
        return Decimal(text)
    except InvalidOperation:
        return None


def search(request):
    # request.GET holds the values from the address, e.g. ?q=cue&brand=Poison
    # .get("q", "") = use "" if that value is missing
    query = request.GET.get("q", "").strip()
    brand = request.GET.get("brand", "")
    min_price = to_decimal(request.GET.get("min_price", ""))
    max_price = to_decimal(request.GET.get("max_price", ""))

    # Start with every item, then narrow down only by what the user filled in
    items = Item.objects.all()
    if query:
        items = items.filter(Q(name__icontains=query) | Q(brand__icontains=query))
    if brand:
        items = items.filter(brand=brand)
    if min_price is not None:
        items = items.filter(price__gte=min_price)   # gte = greater than or equal
    if max_price is not None:
        items = items.filter(price__lte=max_price)   # lte = less than or equal
    items = items.order_by("name")
        # Record the search (only when words were typed, not for filter-only searches)
    if query:
        SearchTerm.objects.create(
            term=query,
            user=request.user if request.user.is_authenticated else None,
            results=items.count(),
        )

    brands = Item.objects.values_list("brand", flat=True).distinct().order_by("brand")

    return render(request, "shop/search.html", {
        "items": items,
        "brands": brands,
        "query": query,
        "selected_brand": brand,
        "min_price": request.GET.get("min_price", ""),
        "max_price": request.GET.get("max_price", ""),
    })


# ---------- Cart (kept in the session, no database table) ----------

def get_cart(request):
    # The cart is a dictionary {"item id": quantity}, e.g. {"3": 2}
    # Returns an empty cart {} if this visitor has none yet
    return request.session.get("cart", {})


@require_POST   # only POST allowed: changing the cart must come from a form with a CSRF token
def cart_add(request, item_id):
    item = get_object_or_404(Item, id=item_id)
    cart = get_cart(request)
    key = str(item.id)                     # session keys are text
    cart[key] = cart.get(key, 0) + 1       # +1 if already there, otherwise starts at 1
    request.session["cart"] = cart         # save it back so Django stores the change
    messages.success(request, f"{item.name} added to your cart.")
    return redirect("cart")


@require_POST
def cart_update(request, item_id):
    cart = get_cart(request)
    key = str(item_id)
    # int() fails on text like "abc", so fall back to 1 instead of crashing
    try:
        quantity = int(request.POST.get("quantity", 1))
    except ValueError:
        quantity = 1
    if key in cart:
        if quantity > 0:
            cart[key] = min(quantity, 99)  # max 99 of one item
        else:
            del cart[key]                  # 0 means remove it
        request.session["cart"] = cart
    return redirect("cart")


@require_POST
def cart_remove(request, item_id):
    cart = get_cart(request)
    cart.pop(str(item_id), None)           # None = no error if it wasn't in the cart
    request.session["cart"] = cart
    return redirect("cart")


def cart_detail(request):
    cart = get_cart(request)
    # One query for all items in the cart (id__in = "id is one of these")
    items = Item.objects.filter(id__in=cart.keys()).order_by("name")
    lines = []
    total = Decimal("0")
    for item in items:
        quantity = cart[str(item.id)]
        line_total = item.price * quantity
        total += line_total
        lines.append({"item": item, "quantity": quantity, "line_total": line_total})
    return render(request, "shop/cart.html", {"lines": lines, "total": total})


# ---------- Checkout and orders ----------

@login_required   # not logged in -> sent to the login page first
@require_POST
def checkout(request):
    cart = get_cart(request)
    items = Item.objects.filter(id__in=cart.keys())
    if not items:
        messages.warning(request, "Your cart is empty.")
        return redirect("cart")

    # atomic = all or nothing: if anything fails, no half-saved order is left
    with transaction.atomic():
        order = Order.objects.create(user=request.user)
        total = Decimal("0")
        for item in items:
            quantity = cart[str(item.id)]
            OrderItem.objects.create(
                order=order, item=item,
                name=item.name, price=item.price, quantity=quantity,
            )
            total += item.price * quantity
        order.total = total
        order.save()

    request.session["cart"] = {}   # empty the cart
    messages.success(request, f"Thank you! Order #{order.id} was placed.")
    return redirect("order_detail", order_id=order.id)


@login_required
def order_list(request):
    # Only this user's orders (related_name="orders" on Order.user)
    orders = request.user.orders.all()
    return render(request, "shop/order_list.html", {"orders": orders})


@login_required
def order_detail(request, order_id):
    # user=request.user: someone else's order number gives 404, not their order
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, "shop/order_detail.html", {"order": order})


# ---------- Ratings (called by jQuery $.ajax, answers with JSON) ----------

@require_POST
def rate_item(request, item_id):
    # JSON error instead of a redirect, because the page reads the answer with JavaScript
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Please log in to rate this item."}, status=403)

    item = get_object_or_404(Item, id=item_id)
    try:
        score = int(request.POST.get("score", 0))
    except ValueError:
        score = 0
    if score < 1 or score > 5:
        return JsonResponse({"error": "The score must be from 1 to 5."}, status=400)

    # Create the rating, or change it if this user already rated this item
    Rating.objects.update_or_create(user=request.user, item=item, defaults={"score": score})

    stats = item.ratings.aggregate(average=Avg("score"), count=Count("id"))
    return JsonResponse({
        "average": round(stats["average"], 1),
        "count": stats["count"],
        "your_score": score,
    })


# ---------- Tournaments ----------

def tournament_list(request):
    # Upcoming only; the database counts players and spots left for each one
    tournaments = (
        Tournament.objects.filter(date__gte=timezone.now())
        .annotate(players=Count("entries"))
        .annotate(spots_left=F("max_players") - F("players"))
    )
    joined_ids = []
    if request.user.is_authenticated:
        joined_ids = list(request.user.tournament_entries.values_list("tournament_id", flat=True))
    return render(request, "shop/tournament_list.html", {
        "tournaments": tournaments,
        "joined_ids": joined_ids,
    })


@login_required
@require_POST
def tournament_join(request, tournament_id):
    tournament = get_object_or_404(Tournament, id=tournament_id, date__gte=timezone.now())
    if tournament.entries.filter(user=request.user).exists():
        messages.info(request, f"You are already signed up for {tournament.name}.")
    elif tournament.entries.count() >= tournament.max_players:
        messages.error(request, f"Sorry, {tournament.name} is full.")
    else:
        TournamentEntry.objects.create(tournament=tournament, user=request.user)
        messages.success(request, f"You are signed up for {tournament.name}. See you at the table!")
    return redirect("tournament_list")


@login_required
@require_POST
def tournament_leave(request, tournament_id):
    # filter(user=request.user): you can only remove your own entry
    TournamentEntry.objects.filter(tournament_id=tournament_id, user=request.user).delete()
    messages.success(request, "Your sign-up was cancelled.")
    return redirect("tournament_list")
