"""Views for user authentication: register, login, logout."""

from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.views import View

from .forms import RegistrationForm
from .models import UserProfile


class RegisterView(View):
    """Handle user registration."""

    template_name = "users/register.html"

    def get(self, request):
        if request.user.is_authenticated:
            return redirect("transactions:dashboard")
        return render(request, self.template_name, {"form": RegistrationForm()})

    def post(self, request):
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            UserProfile.objects.get_or_create(user=user)
            login(request, user)
            messages.success(request, f"Welcome, {user.username}! Your account has been created.")
            return redirect("transactions:dashboard")
        return render(request, self.template_name, {"form": form})


class LoginView(View):
    """Handle user login."""

    template_name = "users/login.html"

    def get(self, request):
        if request.user.is_authenticated:
            return redirect("transactions:dashboard")
        return render(request, self.template_name, {"form": AuthenticationForm()})

    def post(self, request):
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            UserProfile.objects.get_or_create(user=user)
            next_url = request.GET.get("next", "transactions:dashboard")
            return redirect(next_url)
        return render(request, self.template_name, {"form": form})


class LogoutView(View):
    """Handle user logout."""

    def post(self, request):
        logout(request)
        messages.info(request, "You have been logged out.")
        return redirect("users:login")
