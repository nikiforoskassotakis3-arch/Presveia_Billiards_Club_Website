from django.contrib import admin
from .models import Category, Item, ItemView, SearchTerm, Order, OrderItem, Rating, Tournament, TournamentEntry


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "parent")    
    prepopulated_fields = {"slug": ("name",)}   


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ("name", "brand", "category", "price")
    list_filter = ("category", "brand")   
    search_fields = ("name", "brand")    
    prepopulated_fields = {"slug": ("name",)}   


@admin.register(ItemView)
class ItemViewAdmin(admin.ModelAdmin):
    list_display = ("item", "user", "viewed_at")
    list_filter = ("viewed_at",)


@admin.register(SearchTerm)
class SearchTermAdmin(admin.ModelAdmin):
    list_display = ("term", "results", "user", "searched_at")
    search_fields = ("term",)


class OrderItemInline(admin.TabularInline):
    # Shows the lines of an order inside the order's admin page
    model = OrderItem
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "total", "created_at")
    list_filter = ("created_at",)
    inlines = [OrderItemInline]


@admin.register(Rating)
class RatingAdmin(admin.ModelAdmin):
    list_display = ("item", "user", "score", "rated_at")
    list_filter = ("score",)


@admin.register(Tournament)
class TournamentAdmin(admin.ModelAdmin):
    list_display = ("name", "date", "entry_fee", "max_players")


admin.site.register(TournamentEntry)
