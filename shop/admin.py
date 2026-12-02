from django.contrib import admin
from .models import Category, Item


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "parent")      # columns in the list page
    prepopulated_fields = {"slug": ("name",)}   # slug fills in while typing the name


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ("name", "brand", "category", "price")
    list_filter = ("category", "brand")    # filter box on the right
    search_fields = ("name", "brand")      # search box at the top
    prepopulated_fields = {"slug": ("name",)}   # slug fills in while typing the name
