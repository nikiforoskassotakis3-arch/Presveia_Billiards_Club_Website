from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("shop/", views.category_list, name="category_list"),
    # <int:pk> takes the number from the address and gives it to the view as pk
    path("shop/category/<int:pk>/", views.category_detail, name="category_detail"),
]