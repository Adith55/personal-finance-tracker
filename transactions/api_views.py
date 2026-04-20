"""
REST API views using Django REST Framework.

All endpoints are scoped to the authenticated user —
no user can access another user's data.
"""

from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from .models import Transaction, Budget
from .serializers import TransactionSerializer, BudgetSerializer
from . import services


class TransactionListCreateAPIView(generics.ListCreateAPIView):
    """
    GET  /api/transactions/  — list all user transactions (paginated)
    POST /api/transactions/  — create a new transaction
    """

    serializer_class = TransactionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = Transaction.objects.filter(user=self.request.user)
        # Optional query param filters
        start = self.request.query_params.get("start_date")
        end = self.request.query_params.get("end_date")
        category = self.request.query_params.get("category")
        tx_type = self.request.query_params.get("type")
        if start:
            qs = qs.filter(date__gte=start)
        if end:
            qs = qs.filter(date__lte=end)
        if category:
            qs = qs.filter(category=category)
        if tx_type:
            qs = qs.filter(transaction_type=tx_type)
        return qs

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class TransactionDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    """
    GET    /api/transactions/<id>/  — retrieve single transaction
    PUT    /api/transactions/<id>/  — full update
    PATCH  /api/transactions/<id>/  — partial update
    DELETE /api/transactions/<id>/  — delete
    """

    serializer_class = TransactionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # Users can only access their own transactions
        return Transaction.objects.filter(user=self.request.user)


class InsightsAPIView(APIView):
    """
    GET /api/insights/  — return Pandas-generated financial insights.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        data = {
            "summary": services.get_summary(user),
            "monthly_trend": services.get_monthly_trend(user),
            "category_breakdown": services.get_category_breakdown(user),
            "insights": services.get_insights(user),
        }
        return Response(data, status=status.HTTP_200_OK)


class BudgetListCreateAPIView(generics.ListCreateAPIView):
    """
    GET  /api/budgets/  — list all user budgets
    POST /api/budgets/  — create or update a budget
    """

    serializer_class = BudgetSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Budget.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        # Upsert: update existing budget for same category
        Budget.objects.update_or_create(
            user=self.request.user,
            category=serializer.validated_data["category"],
            defaults={"monthly_limit": serializer.validated_data["monthly_limit"]},
        )


class BudgetDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    """
    GET    /api/budgets/<id>/
    PUT    /api/budgets/<id>/
    DELETE /api/budgets/<id>/
    """

    serializer_class = BudgetSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Budget.objects.filter(user=self.request.user)
