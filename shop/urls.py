from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("shop/", views.category_list, name="category_list"),
    path("shop/search/", views.search, name="search"),
    # <slug:slug> takes the readable name from the address and gives it to the view as slug
    path("shop/category/<slug:slug>/", views.category_detail, name="category_detail"),
    path("shop/item/<slug:slug>/", views.item_detail, name="item_detail"),
]