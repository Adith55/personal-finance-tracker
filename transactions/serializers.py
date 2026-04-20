"""
Serializers for Transaction and Budget models.
Used by the DRF API layer.
"""

from rest_framework import serializers
from .models import Transaction, Budget


class TransactionSerializer(serializers.ModelSerializer):
    """Serialize/deserialize Transaction instances."""

    # Human-readable labels for choices
    category_display = serializers.CharField(source="get_category_display", read_only=True)
    transaction_type_display = serializers.CharField(
        source="get_transaction_type_display", read_only=True
    )

    class Meta:
        model = Transaction
        fields = [
            "id",
            "amount",
            "category",
            "category_display",
            "transaction_type",
            "transaction_type_display",
            "date",
            "description",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError("Amount must be greater than zero.")
        return value


class BudgetSerializer(serializers.ModelSerializer):
    """Serialize/deserialize Budget instances."""

    category_display = serializers.CharField(source="get_category_display", read_only=True)

    class Meta:
        model = Budget
        fields = ["id", "category", "category_display", "monthly_limit", "created_at", "updated_at"]
        read_only_fields = ["id", "created_at", "updated_at"]
