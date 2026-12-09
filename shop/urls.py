from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("shop/", views.category_list, name="category_list"),
    path("shop/search/", views.search, name="search"),
    # <slug:slug> takes the readable name from the address and gives it to the view as slug
    path("shop/category/<slug:slug>/", views.category_detail, name="category_detail"),
    path("shop/item/<slug:slug>/", views.item_detail, name="item_detail"),
    path("shop/item/<int:item_id>/rate/", views.rate_item, name="rate_item"),
    # Cart: <int:item_id> only accepts numbers
    path("tournaments/", views.tournament_list, name="tournament_list"),
    path("tournaments/<int:tournament_id>/join/", views.tournament_join, name="tournament_join"),
    path("tournaments/<int:tournament_id>/leave/", views.tournament_leave, name="tournament_leave"),
    path("cart/", views.cart_detail, name="cart"),
    path("cart/add/<int:item_id>/", views.cart_add, name="cart_add"),
    path("cart/update/<int:item_id>/", views.cart_update, name="cart_update"),
    path("cart/remove/<int:item_id>/", views.cart_remove, name="cart_remove"),
    # Checkout and order history
    path("checkout/", views.checkout, name="checkout"),
    path("orders/", views.order_list, name="order_list"),
    path("orders/<int:order_id>/", views.order_detail, name="order_detail"),
]
