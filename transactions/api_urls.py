"""API URL patterns for DRF endpoints."""

from django.urls import path
from .api_views import (
    TransactionListCreateAPIView,
    TransactionDetailAPIView,
    InsightsAPIView,
    BudgetListCreateAPIView,
    BudgetDetailAPIView,
)

app_name = "api"

urlpatterns = [
    path("transactions/", TransactionListCreateAPIView.as_view(), name="transaction-list"),
    path("transactions/<int:pk>/", TransactionDetailAPIView.as_view(), name="transaction-detail"),
    path("insights/", InsightsAPIView.as_view(), name="insights"),
    path("budgets/", BudgetListCreateAPIView.as_view(), name="budget-list"),
    path("budgets/<int:pk>/", BudgetDetailAPIView.as_view(), name="budget-detail"),
]
