# PrepiBud

A friendly planner for your whole-life routine: identity, life vision, goals and habits, and how consistent you are.

## Run it

```
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver   # http://127.0.0.1:8000
python manage.py test        # run the tests
```

## Where things are

- `intent/`: why and what (`intent.md`, `spec.md`)
- `docs/`: data model, designs, brand
- `CLAUDE.md`: how we work with Claude
