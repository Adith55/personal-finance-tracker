"""
Forms for Transaction and Budget management.
"""

from django import forms
from .models import Transaction, Budget


class TransactionForm(forms.ModelForm):
    """Form for creating and editing transactions."""

    class Meta:
        model = Transaction
        fields = ["amount", "category", "transaction_type", "date", "description"]
        widgets = {
            "date": forms.DateInput(attrs={"type": "date"}),
            "description": forms.TextInput(attrs={"placeholder": "Optional description"}),
            "amount": forms.NumberInput(attrs={"step": "0.01", "min": "0.01"}),
        }


class BudgetForm(forms.ModelForm):
    """Form for creating or updating a budget limit."""

    class Meta:
        model = Budget
        fields = ["category", "monthly_limit"]
        widgets = {
            "monthly_limit": forms.NumberInput(attrs={"step": "0.01", "min": "0.01"}),
        }


class TransactionFilterForm(forms.Form):
    """Filter form for the transaction list view."""

    start_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={"type": "date"}),
    )
    end_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={"type": "date"}),
    )
    category = forms.ChoiceField(required=False)
    transaction_type = forms.ChoiceField(required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from .models import Category, TransactionType

        self.fields["category"].choices = [("", "All Categories")] + list(Category.choices)
        self.fields["transaction_type"].choices = [("", "All Types")] + list(
            TransactionType.choices
        )
