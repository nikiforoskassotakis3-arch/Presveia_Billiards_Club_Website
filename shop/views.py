from django.shortcuts import render
from .models import Category


def home(request):
    return render(request, "shop/home.html")


def category_list(request):
    # Only top-level categories, no parent
    categories = Category.objects.filter(parent__isnull=True).order_by("name")
    # The dictionary is the "context": it sends the data to the template
    return render(request, "shop/category_list.html", {"categories": categories})