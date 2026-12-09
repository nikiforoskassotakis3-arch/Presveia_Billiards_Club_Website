from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("users/", views.user_list, name="user_list"),
    path("users/add/", views.user_form, name="manage_user_add"),
    path("users/<int:user_id>/edit/", views.user_form, name="manage_user_edit"),
    path("users/<int:user_id>/delete/", views.user_delete, name="manage_user_delete"),
    path("items/", views.item_list, name="manage_items"),
    path("items/add/", views.item_form, name="manage_item_add"),
    path("items/<int:item_id>/edit/", views.item_form, name="manage_item_edit"),
    path("items/<int:item_id>/delete/", views.item_delete, name="manage_item_delete"),
    path("categories/", views.category_list, name="manage_categories"),
    path("categories/add/", views.category_form, name="manage_category_add"),
    path("categories/<int:category_id>/edit/", views.category_form, name="manage_category_edit"),
    path("categories/<int:category_id>/delete/", views.category_delete, name="manage_category_delete"),
    path("tournaments/", views.tournament_manage_list, name="manage_tournaments"),
    path("tournaments/add/", views.tournament_form, name="manage_tournament_add"),
    path("tournaments/<int:tournament_id>/edit/", views.tournament_form, name="manage_tournament_edit"),
    path("tournaments/<int:tournament_id>/delete/", views.tournament_delete, name="manage_tournament_delete"),
    path("analytics/", views.analytics, name="analytics"),
    path("analytics/data/", views.analytics_data, name="analytics_data"),
]
