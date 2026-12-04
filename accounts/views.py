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
        # First visit show an empty form
        form = RegisterForm()
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .forms import ProfileForm, RegisterForm


def register(request):
    # Someone already logged in doesn't need to register
    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()          # creates the User with a hashed password
            login(request, user)        # log them in straight away
            messages.success(request, f"Welcome, {user.username}! Your account was created.")
            return redirect("home")
    else:
        form = RegisterForm()

    return render(request, "accounts/register.html", {"form": form})


@login_required
def profile(request):
    # request.user = whoever is logged in, so users only ever see their own profile
    return render(request, "accounts/profile.html")


@login_required
def profile_edit(request):
    if request.method == "POST":
        # instance=request.user edits this existing user instead of creating a new one
        form = ProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Your profile was updated.")
            return redirect("profile")
    else:
     # show the form already filled with the current details
        form = ProfileForm(instance=request.user)

    return render(request, "accounts/profile_edit.html", {"form": form})
    # GET, or POST with errors
    return render(request, "accounts/register.html", {"form": form})