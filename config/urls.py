"""Root URL configuration for Personal Finance Tracker."""

from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("users/", include("users.urls", namespace="users")),
    path("", include("transactions.urls", namespace="transactions")),
    # API endpoints served under /api/
    path("api/", include("transactions.api_urls", namespace="api")),
    # Root redirect to dashboard
    path("", RedirectView.as_view(url="/dashboard/", permanent=False)),
]
