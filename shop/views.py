from django.shortcuts import render, get_object_or_404
from .models import Category


def home(request):
    return render(request, "shop/home.html")


def category_list(request):
    # Only top-level categories, no parent
    categories = Category.objects.filter(parent__isnull=True).order_by("name")
    # The dictionary is the "context": it sends the data to the template
    return render(request, "shop/category_list.html", {"categories": categories})


def category_detail(request, pk):
    # pk = the category's id from the URL, e.g. /shop/category/3/ → pk = 3
    # get_object_or_404: if no category has that id, show "404 Not Found" instead of crashing
    category = get_object_or_404(Category, pk=pk)
    subcategories = category.children.all().order_by("name")
    items = category.items.all().order_by("name")
    return render(request, "shop/category_detail.html", {
        "category": category,
        "subcategories": subcategories,
        "items": items,
    })