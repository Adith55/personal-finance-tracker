"""URL patterns for template-rendering views."""

from django.urls import path
from .views import (
    DashboardView,
    TransactionListView,
    TransactionCreateView,
    TransactionUpdateView,
    TransactionDeleteView,
    BudgetListView,
    BudgetCreateView,
    BudgetDeleteView,
    ExportCSVView,
)

app_name = "transactions"

urlpatterns = [
    path("dashboard/", DashboardView.as_view(), name="dashboard"),
    path("transactions/", TransactionListView.as_view(), name="list"),
    path("transactions/add/", TransactionCreateView.as_view(), name="create"),
    path("transactions/<int:pk>/edit/", TransactionUpdateView.as_view(), name="update"),
    path("transactions/<int:pk>/delete/", TransactionDeleteView.as_view(), name="delete"),
    path("budgets/", BudgetListView.as_view(), name="budget_list"),
    path("budgets/add/", BudgetCreateView.as_view(), name="budget_create"),
    path("budgets/<int:pk>/delete/", BudgetDeleteView.as_view(), name="budget_delete"),
    path("export/csv/", ExportCSVView.as_view(), name="export_csv"),
]
