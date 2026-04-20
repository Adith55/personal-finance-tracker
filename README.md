# 💰 Personal Finance Tracker with Insights

A production-ready Django web application for tracking personal income and expenses,
with a Pandas-powered analytics engine, interactive Chart.js dashboards, and a full REST API.

---

## 🔧 Tech Stack

| Layer       | Technology                            |
|-------------|---------------------------------------|
| Backend     | Python 3.11+, Django 6, DRF           |
| Analytics   | Pandas                                |
| Database    | SQLite (dev) / PostgreSQL (prod-ready)|
| Frontend    | Django Templates, Bootstrap 5, Chart.js|
| Static      | WhiteNoise                            |
| Auth        | Django built-in authentication        |

---

## 📁 Project Structure

```
expense_tracker/
├── config/                  # Django project configuration
│   ├── settings.py          # All settings (env-var driven)
│   ├── urls.py              # Root URL routing
│   └── wsgi.py
├── users/                   # Authentication app
│   ├── models.py            # UserProfile
│   ├── views.py             # Register / Login / Logout
│   ├── forms.py             # Registration form
│   ├── urls.py
│   └── admin.py
├── transactions/            # Core finance app
│   ├── models.py            # Transaction, Budget models
│   ├── views.py             # Template views (dashboard, CRUD)
│   ├── api_views.py         # DRF API views
│   ├── serializers.py       # DRF serializers
│   ├── services.py          # Pandas insights engine (business logic)
│   ├── forms.py             # Transaction + filter forms
│   ├── urls.py              # Template URL patterns
│   ├── api_urls.py          # API URL patterns
│   ├── admin.py
│   └── management/commands/
│       └── seed_data.py     # Demo data seeder
├── templates/               # HTML templates
│   ├── base.html
│   ├── users/
│   │   ├── login.html
│   │   └── register.html
│   └── transactions/
│       ├── dashboard.html
│       ├── transaction_list.html
│       ├── transaction_form.html
│       ├── transaction_confirm_delete.html
│       ├── budget_list.html
│       └── budget_confirm_delete.html
├── static/
│   └── css/style.css
├── .env                     # Environment variables (do not commit)
├── requirements.txt
└── manage.py
```

---

## 🚀 Setup Instructions

### 1. Clone the repository
```bash
git clone <repo-url>
cd expense_tracker
```

### 2. Create and activate virtual environment
```bash
# Windows
py -m venv venv
.\venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment variables
Copy `.env` and update values as needed:
```bash
cp .env .env.local
```
Key variables:
```
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
```

### 5. Run migrations
```bash
python manage.py migrate
```

### 6. Seed demo data (optional)
```bash
python manage.py seed_data
# Creates user: demo / demopass123
```

### 7. Create admin superuser
```bash
python manage.py createsuperuser
```

### 8. Start the development server
```bash
python manage.py runserver
```

Visit **http://127.0.0.1:8000** — you'll be redirected to the dashboard.

---

## 🌐 Pages & Routes

| URL                              | Description                        |
|----------------------------------|------------------------------------|
| `/dashboard/`                    | Main dashboard with charts         |
| `/transactions/`                 | Full transaction list (filterable) |
| `/transactions/add/`             | Add income/expense                 |
| `/transactions/<id>/edit/`       | Edit transaction                   |
| `/transactions/<id>/delete/`     | Delete transaction                 |
| `/budgets/`                      | Manage monthly budget limits       |
| `/export/csv/`                   | Download CSV export                |
| `/users/login/`                  | Login                              |
| `/users/register/`               | Register                           |
| `/admin/`                        | Django admin panel                 |

---

## 🔌 REST API Endpoints

All API endpoints require session authentication (`/users/login/` first).

| Method | Endpoint                     | Description                  |
|--------|------------------------------|------------------------------|
| GET    | `/api/transactions/`         | List transactions (filterable)|
| POST   | `/api/transactions/`         | Create a transaction         |
| GET    | `/api/transactions/<id>/`    | Get single transaction       |
| PUT    | `/api/transactions/<id>/`    | Full update                  |
| PATCH  | `/api/transactions/<id>/`    | Partial update               |
| DELETE | `/api/transactions/<id>/`    | Delete                       |
| GET    | `/api/insights/`             | Get Pandas analytics         |
| GET    | `/api/budgets/`              | List budgets                 |
| POST   | `/api/budgets/`              | Create/update budget         |

### Query Parameters (GET /api/transactions/)
- `start_date=YYYY-MM-DD`
- `end_date=YYYY-MM-DD`  
- `category=food|travel|bills|...`
- `type=income|expense`

---

## 📊 Insights Engine

The `/api/insights/` endpoint (and dashboard) uses **Pandas** to compute:

- **Summary** — Total income, expenses, current balance
- **Monthly Trend** — Last 6 months income vs expense (bar chart)
- **Category Breakdown** — Current month expenses by category (pie chart)
- **Smart Insights:**
  - Month-over-month spending comparison (%)
  - Savings rate for current month
  - Highest spending category
  - Alert if spending increased >20% vs last month
  - Alert if savings rate < 10%
  - Budget breach alerts (80% warning, 100% exceeded)

---

## 🐘 Switch to PostgreSQL (Production)

1. Install psycopg2: `pip install psycopg2-binary`
2. In `config/settings.py`, uncomment the PostgreSQL `DATABASES` block
3. Set environment variables: `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`
4. Run `python manage.py migrate`

---

## 🔒 Security Notes

- All views and API endpoints are scoped per user — no data leakage between users
- CSRF protection enabled on all forms
- Production security headers auto-enabled when `DEBUG=False`
- Passwords validated with Django's built-in validators
- Secret key loaded from environment variable

---

## 🐳 Deployment Checklist

- [ ] Set `DEBUG=False` in `.env`
- [ ] Generate a strong `SECRET_KEY`
- [ ] Configure `ALLOWED_HOSTS` with your domain
- [ ] Switch to PostgreSQL
- [ ] Run `python manage.py collectstatic`
- [ ] Use gunicorn + nginx (or platform like Railway / Render / Heroku)
