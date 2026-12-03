from decimal import Decimal, InvalidOperation

from django.db.models import Q
from django.shortcuts import render, get_object_or_404
from .models import Category, Item, ItemView, SearchTerm


def home(request):
    return render(request, "shop/home.html")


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
    return render(request, "shop/item_detail.html", {"item": item})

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