from django.contrib import messages
from django.contrib.auth import login
from django.shortcuts import redirect, render

from .forms import RegisterForm


def register(request):
    # Someone already logged in doesn't need to register
    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":
        # fill form that was sent
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()          # creates the User with a hashed password
            login(request, user)        # log them in straight away
            messages.success(request, f"Welcome, {user.username}! Your account was created.")
            return redirect("home")
    else:
        # First visit (GET): show an empty form
        form = RegisterForm()

    # GET, or POST with errors
    return render(request, "accounts/register.html", {"form": form})