"""Admin configuration for Transaction and Budget models."""

from django.contrib import admin
from .models import Transaction, Budget


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ["user", "transaction_type", "category", "amount", "date", "description"]
    list_filter = ["transaction_type", "category", "date"]
    search_fields = ["user__username", "description"]
    date_hierarchy = "date"


@admin.register(Budget)
class BudgetAdmin(admin.ModelAdmin):
    list_display = ["user", "category", "monthly_limit"]
    list_filter = ["category"]
    search_fields = ["user__username"]
