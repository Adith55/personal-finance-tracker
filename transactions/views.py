"""
Template-rendering views for the Personal Finance Tracker.

All views require authentication. Business logic is delegated to services.py.
"""

import csv
from datetime import date

from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.http import HttpResponse
from django.shortcuts import redirect, get_object_or_404
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, TemplateView

from .models import Transaction, Budget
from .forms import TransactionForm, BudgetForm, TransactionFilterForm
from . import services


class DashboardView(LoginRequiredMixin, TemplateView):
    """Main dashboard: summary cards + charts + insights."""

    template_name = "transactions/dashboard.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        user = self.request.user
        ctx["summary"] = services.get_summary(user)
        ctx["monthly_trend"] = services.get_monthly_trend(user)
        ctx["category_breakdown"] = services.get_category_breakdown(user)
        ctx["insights"] = services.get_insights(user)
        ctx["recent_transactions"] = Transaction.objects.filter(user=user)[:5]
        return ctx


class TransactionListView(LoginRequiredMixin, ListView):
    """Paginated, filterable list of all user transactions."""

    template_name = "transactions/transaction_list.html"
    context_object_name = "transactions"
    paginate_by = 20

    def get_queryset(self):
        qs = Transaction.objects.filter(user=self.request.user)
        form = TransactionFilterForm(self.request.GET)
        if form.is_valid():
            if form.cleaned_data.get("start_date"):
                qs = qs.filter(date__gte=form.cleaned_data["start_date"])
            if form.cleaned_data.get("end_date"):
                qs = qs.filter(date__lte=form.cleaned_data["end_date"])
            if form.cleaned_data.get("category"):
                qs = qs.filter(category=form.cleaned_data["category"])
            if form.cleaned_data.get("transaction_type"):
                qs = qs.filter(transaction_type=form.cleaned_data["transaction_type"])
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["filter_form"] = TransactionFilterForm(self.request.GET)
        return ctx


class TransactionCreateView(LoginRequiredMixin, CreateView):
    """Create a new income or expense transaction."""

    model = Transaction
    form_class = TransactionForm
    template_name = "transactions/transaction_form.html"
    success_url = reverse_lazy("transactions:list")

    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, "Transaction added successfully.")
        return super().form_valid(form)


class TransactionUpdateView(LoginRequiredMixin, UpdateView):
    """Edit an existing transaction (only owner can edit)."""

    model = Transaction
    form_class = TransactionForm
    template_name = "transactions/transaction_form.html"
    success_url = reverse_lazy("transactions:list")

    def get_queryset(self):
        return Transaction.objects.filter(user=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, "Transaction updated.")
        return super().form_valid(form)


class TransactionDeleteView(LoginRequiredMixin, DeleteView):
    """Delete a transaction (only owner can delete)."""

    model = Transaction
    template_name = "transactions/transaction_confirm_delete.html"
    success_url = reverse_lazy("transactions:list")

    def get_queryset(self):
        return Transaction.objects.filter(user=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, "Transaction deleted.")
        return super().form_valid(form)


class BudgetListView(LoginRequiredMixin, ListView):
    """View and manage monthly budgets per category."""

    template_name = "transactions/budget_list.html"
    context_object_name = "budgets"

    def get_queryset(self):
        return Budget.objects.filter(user=self.request.user)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["form"] = BudgetForm()
        return ctx


class BudgetCreateView(LoginRequiredMixin, CreateView):
    """Create a new budget limit."""

    model = Budget
    form_class = BudgetForm
    success_url = reverse_lazy("transactions:budget_list")

    def form_valid(self, form):
        form.instance.user = self.request.user
        # Use update_or_create so users can reset their budget easily
        Budget.objects.update_or_create(
            user=self.request.user,
            category=form.cleaned_data["category"],
            defaults={"monthly_limit": form.cleaned_data["monthly_limit"]},
        )
        messages.success(self.request, "Budget saved.")
        return redirect(self.success_url)

    def form_invalid(self, form):
        messages.error(self.request, "Failed to save budget. Please check the form.")
        return redirect(self.success_url)


class BudgetDeleteView(LoginRequiredMixin, DeleteView):
    """Delete a budget limit."""

    model = Budget
    template_name = "transactions/budget_confirm_delete.html"
    success_url = reverse_lazy("transactions:budget_list")

    def get_queryset(self):
        return Budget.objects.filter(user=self.request.user)


class ExportCSVView(LoginRequiredMixin, View):
    """Export all (optionally filtered) transactions as a CSV file."""

    def get(self, request):
        qs = Transaction.objects.filter(user=request.user)

        # Apply same date-range filters as list view
        start_date = request.GET.get("start_date")
        end_date = request.GET.get("end_date")
        category = request.GET.get("category")
        transaction_type = request.GET.get("transaction_type")

        if start_date:
            qs = qs.filter(date__gte=start_date)
        if end_date:
            qs = qs.filter(date__lte=end_date)
        if category:
            qs = qs.filter(category=category)
        if transaction_type:
            qs = qs.filter(transaction_type=transaction_type)

        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = (
            f'attachment; filename="transactions_{date.today().isoformat()}.csv"'
        )

        writer = csv.writer(response)
        writer.writerow(["ID", "Date", "Type", "Category", "Amount", "Description"])
        for tx in qs:
            writer.writerow(
                [tx.id, tx.date, tx.transaction_type, tx.category, tx.amount, tx.description]
            )

        return response
