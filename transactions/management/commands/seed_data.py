"""
Management command to seed sample data for testing/demo purposes.

Usage:
    python manage.py seed_data
    python manage.py seed_data --username demo --password demo1234
"""

import random
from datetime import date, timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.contrib.auth.models import User

from transactions.models import Transaction, Budget, Category, TransactionType
from users.models import UserProfile


class Command(BaseCommand):
    help = "Seed the database with sample transactions for a demo user."

    def add_arguments(self, parser):
        parser.add_argument("--username", default="demo", help="Demo username")
        parser.add_argument("--password", default="demopass123", help="Demo password")
        parser.add_argument("--email", default="demo@financetracker.dev", help="Demo email")

    def handle(self, *args, **options):
        username = options["username"]
        password = options["password"]
        email = options["email"]

        # Create or get demo user
        user, created = User.objects.get_or_create(username=username)
        if created:
            user.set_password(password)
            user.email = email
            user.save()
            UserProfile.objects.get_or_create(user=user)
            self.stdout.write(self.style.SUCCESS(f"Created user: {username} / {password}"))
        else:
            self.stdout.write(f"Using existing user: {username}")

        # Clear existing transactions for clean seed
        Transaction.objects.filter(user=user).delete()
        Budget.objects.filter(user=user).delete()

        today = date.today()

        # -------------------------------------------------------------------
        # Income transactions (last 6 months)
        # -------------------------------------------------------------------
        income_entries = []
        for month_offset in range(6):
            tx_date = today.replace(day=1) - timedelta(days=month_offset * 30)
            income_entries.append(
                Transaction(
                    user=user,
                    amount=Decimal(str(random.randint(4500, 6000))),
                    category=Category.SALARY,
                    transaction_type=TransactionType.INCOME,
                    date=tx_date,
                    description="Monthly salary",
                )
            )
            # Occasional investment income
            if month_offset % 2 == 0:
                income_entries.append(
                    Transaction(
                        user=user,
                        amount=Decimal(str(random.randint(200, 800))),
                        category=Category.INVESTMENT,
                        transaction_type=TransactionType.INCOME,
                        date=tx_date + timedelta(days=10),
                        description="Dividend income",
                    )
                )

        Transaction.objects.bulk_create(income_entries)

        # -------------------------------------------------------------------
        # Expense transactions (spread across last 6 months)
        # -------------------------------------------------------------------
        expense_templates = [
            (Category.FOOD, 80, 250, "Groceries"),
            (Category.FOOD, 20, 80, "Restaurant dinner"),
            (Category.TRAVEL, 50, 300, "Uber/transport"),
            (Category.BILLS, 100, 200, "Electricity bill"),
            (Category.BILLS, 50, 120, "Internet bill"),
            (Category.ENTERTAINMENT, 15, 100, "Netflix / streaming"),
            (Category.HEALTH, 30, 200, "Pharmacy / gym"),
            (Category.SHOPPING, 50, 400, "Online shopping"),
            (Category.EDUCATION, 20, 150, "Online course"),
        ]

        expense_entries = []
        for month_offset in range(6):
            base_date = today.replace(day=1) - timedelta(days=month_offset * 30)
            # Pick 6–10 random expenses per month
            for _ in range(random.randint(6, 10)):
                cat, low, high, desc = random.choice(expense_templates)
                tx_date = base_date + timedelta(days=random.randint(0, 27))
                expense_entries.append(
                    Transaction(
                        user=user,
                        amount=Decimal(str(random.randint(low, high))),
                        category=cat,
                        transaction_type=TransactionType.EXPENSE,
                        date=tx_date,
                        description=desc,
                    )
                )

        Transaction.objects.bulk_create(expense_entries)

        # -------------------------------------------------------------------
        # Budget limits
        # -------------------------------------------------------------------
        budgets = [
            (Category.FOOD, Decimal("500.00")),
            (Category.TRAVEL, Decimal("300.00")),
            (Category.BILLS, Decimal("350.00")),
            (Category.ENTERTAINMENT, Decimal("150.00")),
            (Category.SHOPPING, Decimal("400.00")),
        ]
        for cat, limit in budgets:
            Budget.objects.create(user=user, category=cat, monthly_limit=limit)

        total = Transaction.objects.filter(user=user).count()
        self.stdout.write(
            self.style.SUCCESS(
                f"Seeded {total} transactions and {len(budgets)} budgets for '{username}'.\n"
                f"Login at http://127.0.0.1:8000/users/login/ with: {username} / {password}"
            )
        )
