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
(To be filled in once the project is scaffolded: run server, run tests, migrate.)
