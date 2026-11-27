# PrepiBud

A friendly planner for your whole-life routine, from your life vision to goals and habits, grounded in your identity.

## Source documents (read these first, do not duplicate their content)
- `intent/intent.md`: problem, outcome, constraints. The intent wins over `docs/product-vision.md`.
- `intent/spec.md`: user journey, requirements (R1..), design. Refer to requirements by number.
- `docs/data-model.mmd`: the data model. It is the source of truth for the database.

## Stack
- Django (Python), SQLite locally. Keep the database swappable (MariaDB later): no SQLite-only features.
- Server-rendered templates with HTMX for interactions. JavaScript only where needed (onboarding animation).
- No authentication in the MVP, but all user data hangs off a `User` record (one default user).

## Rules
- Any model change updates `docs/data-model.mmd` in the same commit.
- Removing means archiving (`archived_at`). Never hard-delete user content.
- Predefined habits and their evidence live in the database (templates), not in code.
- Vocabulary: a habit is one repeating behaviour. A protocol is a named set of habits (not in the MVP).
- Safety: general lifestyle guidance, not medical advice. No pre-filled numeric body targets. Adults only.
- Work on a branch, small commits, tests with each feature. Open a PR only when something works.

## Commands
Set up once (Python 3.10 or newer):
```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
```
Then, with the virtual environment active:
- Run the server: `python manage.py runserver` (open http://127.0.0.1:8000)
- Run all tests: `python manage.py test`
- Run one app's tests: `python manage.py test core`
- Check the project: `python manage.py check`
- Start setup again from the welcome (deletes all local data): `python manage.py reset_demo --yes`
- After a model change: `python manage.py makemigrations`, then `python manage.py migrate`, and update `docs/data-model.mmd` in the same commit.

Layout: `config/` has the settings and root URLs, `core/` has the user, home, health and install files, `onboarding/` has the welcome screens and finishing setup, `vision/` has the identity statement and the areas of life, `templates/` holds the shared templates, `static/` holds the CSS, fonts, brand images and HTMX. New features get their own app. Business rules live in plain Python modules, not in views, so a future native app could reuse them.
