# Campus Events

A university event registration system built with Django 5.2. Students browse and register, organizers manage their own events, and administrators manage users and roles.

Local walkthrough: [campus-demo.mp4](campus-demo.mp4).

## Run locally

Requires Python 3.12 or newer.

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Open http://127.0.0.1:8000/. Times are shown and entered in UTC. SQLite is the local default; set `DATABASE_URL` to a PostgreSQL URL to use PostgreSQL.

## Demo accounts

All four accounts use the disposable password `CampusDemo!2026`:

| Username | Role |
|---|---|
| student_demo | Student, confirmed in the sample lab |
| student_queue | Student, first on its waiting list |
| organizer_demo | Organizer |
| admin_demo | Admin, at /admin/ |

Use the organizer to create events or inspect participants. Sign in as student_demo and cancel the lab registration, then sign in as student_queue to see automatic promotion. The admin panel can grant the organizer role. Seed only a disposable demo database: the command creates publicly documented admin credentials.

## Tests

```bash
python manage.py test
```

GitHub Actions runs the suite against PostgreSQL on every push and pull request. Tests cover R1–R7, authorization, login/logout, ownership, FIFO promotion and concurrent registrations. To check migrations: `python manage.py makemigrations --check --dry-run`.

## Design

Django MVT handles requests and templates. Models define persistence and constraints; `events/services.py` owns mutations and business rules. Views enforce HTTP boundaries and call services. The event row is locked inside a transaction before registrations or capacity are changed. PostgreSQL uses row locks; SQLite uses immediate write transactions for local development. A unique constraint prevents duplicate registrations. Registration IDs define queue order. Cancelling an event retains registrations for My Events.

## Deploy

The included `render.yaml` describes a Render web service and PostgreSQL database. Create a Blueprint from the repository, set `ALLOWED_HOSTS` to the service hostname and `CSRF_TRUSTED_ORIGINS` to its HTTPS origin. The blueprint generates a random `SECRET_KEY` and supplies `DATABASE_URL`. `DB_SSLMODE` defaults to `require`; the blueprint uses `prefer` for Render's internal network. Build runs collectstatic; startup runs migrations and Gunicorn. For a disposable classroom deployment, set `SEED_DEMO=true` to create the documented demo accounts at startup. This grants public access to the demo admin account; never enable it on a system containing private data. Check hosting plans and database expiration before provisioning. Never commit secrets or .env files.

## AI use

OpenAI Codex assisted with architecture, implementation, templates, tests, and deployment configuration. The service layer and permissions were reviewed alongside automated tests. See [PROMPTS.md](PROMPTS.md) for the work log and [AGENTS.md](AGENTS.md) for architecture rules.
