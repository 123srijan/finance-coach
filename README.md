# Finance Coach

Finance Coach is a personal finance web application built with Flask, SQLAlchemy, and responsive HTML/CSS/JavaScript. It helps users track monthly income and expenses, manage category budgets, monitor savings goals, log recurring bill reminders, and export their records to CSV—with full English and Hindi support and five selectable themes.

## Features

- **Authentication:** Email/password registration and login, plus **Continue with Google** (Authlib OAuth 2.0) with automatic account linking to preserve existing financial records and a clear status notice when credentials are not yet configured.
- **Privacy-First Google Analytics (GA4):** Uses Measurement ID `G-F8DYQ3PRBH` strictly on public pages (`/` and `/privacy`) after explicit user consent, with duplicate page-view prevention and consent withdrawal. Private dashboards and financial records are never tracked.
- **Dashboard & Reliable Arithmetic:** Monthly income, expenses, net balance (`income - expenses`), and safe zero-income savings rate using Python `decimal.Decimal`.
- **Transactions:** Add, delete, search, filter, sort, paginate, prevent accidental duplicate submissions, and export to CSV.
- **Monthly Budgets & Savings Goals:** Independent monthly category budgets with overspending indicators, plus savings goals kept separate from normal expenses.
- **Recurring Reminders & Insights:** Confirm or dismiss monthly bill reminders without auto-duplication, plus rule-based educational insights derived from real records.
- **Themes & Languages:** Light, Dark, Bright, Dim, and System themes persisted per user and browser, plus English and Hindi (`en` / `hi`) translations.

## Folder Structure

```text
finance-coach/
├── app.py                  # Flask + Vercel WSGI entry point (with ProxyFix)
├── vercel.json             # Vercel Python deployment config
├── requirements.txt        # Python dependencies
├── .env.example            # Environment variable placeholders
├── README.md
├── finance_coach/
│   ├── __init__.py         # App factory, OAuth setup, i18n context
│   ├── config.py           # Dev, Vercel Prod, and Test configs
│   ├── extensions.py       # SQLAlchemy & Authlib OAuth
│   ├── models/             # User, Transaction, Budget, SavingsGoal, RecurringExpense
│   ├── routes/             # Blueprints (public, auth, dashboard, transactions, budgets, goals, recurring, settings)
│   ├── services/           # Decimal finance_math, insights, csv_export, i18n
│   └── translations/       # en.json, hi.json
├── static/                 # CSS (tokens, 5 themes, app), JS (analytics, theme, charts, transactions), SVG
├── templates/              # Separate base_public.html (GA4) and base_app.html (no GA4)
└── tests/                  # Isolated pytest & unittest suite
```

## Run Locally

1. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   # Windows: .venv\Scripts\activate
   # macOS/Linux: source .venv/bin/activate
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` and fill in `SECRET_KEY` (and optional Google OAuth keys).
4. Start the app:
   ```bash
   python app.py
   ```
   Open `http://127.0.0.1:5000`.

## Running Tests

```bash
pytest -v
```

## Vercel Deployment Prerequisites

> **Important:** Vercel serverless functions use an ephemeral filesystem. **Do not rely on local SQLite for production data.** Provision a managed PostgreSQL database (such as Neon, Supabase, or Vercel Postgres) and set `DATABASE_URL` in Vercel.

Set these **Environment Variables** in **Vercel → Project Settings → Environment Variables**:
- `SECRET_KEY`: Long random string for Flask session signing.
- `DATABASE_URL`: PostgreSQL connection string (`postgresql://...`).
- `GOOGLE_CLIENT_ID`: From Google Cloud Console OAuth 2.0 Web Client.
- `GOOGLE_CLIENT_SECRET`: From Google Cloud Console OAuth 2.0 Web Client.

### Google Sign-In Setup (Manual Step)
1. Open **Google Cloud Console → APIs & Services → Credentials**.
2. Create an **OAuth 2.0 Client ID** (Application type: **Web application**).
3. Add **Authorized redirect URIs**:
   - `https://finance-coach-seven.vercel.app/auth/google/callback`
   - `http://127.0.0.1:5000/auth/google/callback`
4. Paste the Client ID and Client Secret into Vercel Environment Variables and redeploy.

## Verifying Google Analytics (`G-F8DYQ3PRBH`)

1. Open your deployed site in an incognito window.
2. Click **Decline** on the consent banner and confirm in DevTools → Network that zero requests go to `google-analytics.com`.
3. Visit `/privacy`, click **Accept Public Analytics**, and check **GA4 → Reports → Realtime** (and **Admin → DebugView**). Confirm exactly one `page_view` per public page load.
4. Sign in to `/dashboard` and confirm in DevTools → Network that `analytics.js` is not loaded and zero GA4 requests fire on private pages.
5. In **GA4 Admin → Data Streams → Enhanced measurement**, turn **OFF** *Form interactions* and *Site search* to prevent collecting form details or query parameters.
