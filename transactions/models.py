"""
Transaction and Budget models.

Each transaction belongs to a user (isolated financial data).
Budget allows setting spending limits per category.
"""

from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from decimal import Decimal


class Category(models.TextChoices):
    FOOD = "food", "Food & Dining"
    TRAVEL = "travel", "Travel"
    BILLS = "bills", "Bills & Utilities"
    ENTERTAINMENT = "entertainment", "Entertainment"
    HEALTH = "health", "Health & Medical"
    SHOPPING = "shopping", "Shopping"
    EDUCATION = "education", "Education"
    SALARY = "salary", "Salary"
    INVESTMENT = "investment", "Investment"
    OTHER = "other", "Other"


class TransactionType(models.TextChoices):
    INCOME = "income", "Income"
    EXPENSE = "expense", "Expense"


class Transaction(models.Model):
    """Represents a single financial transaction for a user."""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="transactions")
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    category = models.CharField(max_length=20, choices=Category.choices, default=Category.OTHER)
    transaction_type = models.CharField(
        max_length=10, choices=TransactionType.choices, default=TransactionType.EXPENSE
    )
    date = models.DateField()
    description = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-date", "-created_at"]
        indexes = [
            models.Index(fields=["user", "date"]),
            models.Index(fields=["user", "transaction_type"]),
            models.Index(fields=["user", "category"]),
        ]

    def __str__(self):
        return f"{self.transaction_type.upper()} | {self.category} | {self.amount} | {self.date}"


class Budget(models.Model):
    """Monthly spending limit per category for a user."""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="budgets")
    category = models.CharField(max_length=20, choices=Category.choices)
    monthly_limit = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        # One budget limit per category per user
        unique_together = ("user", "category")

    def __str__(self):
        return f"Budget({self.user.username} | {self.category} | {self.monthly_limit})"
