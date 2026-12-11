"""Rules for goals, in plain Python so a future native app could reuse them (R7, R12, R13)."""
from django.utils import timezone

from vision.services import active_dimensions

from decimal import Decimal, InvalidOperation

from .models import Goal, GoalStatusChange, GoalUpdate

# The three goals every new user starts with (R12): (area name, title, state).
SAMPLE_GOALS = [
    ("Physical health and energy", "Keep or improve strength",
     "Strong enough for everyday life and the activities I enjoy."),
    ("Physical health and energy", "Nourishing your body",
     "Eating mostly whole, minimally processed foods."),
    ("Mental and emotional wellbeing", "Live happily and in line with your identity",
     "Feeling content and living in line with who I am."),
]


def active_goals(dimension):
    return dimension.goals.filter(archived_at__isnull=True)


def ensure_sample_goals(user):
    """Add the three sample goals once. Never again, even if the user removed them all (R12)."""
    if Goal.objects.filter(dimension__user=user).exists():
        return
    dimensions = {d.name: d for d in active_dimensions(user)}
    for area, title, state in SAMPLE_GOALS:
        if area in dimensions:
            create_goal(dimension=dimensions[area], title=title, kind=Goal.STATE, description=state)


def goals_by_area(user):
    """Active areas that have at least one active goal, each with its goals (R7)."""
    groups = []
    for dimension in active_dimensions(user):
        goals = list(active_goals(dimension))
        if goals:
            groups.append({"dimension": dimension, "goals": goals})
    return groups


def archive_goal(goal):
    """Remove a goal: it is archived, never deleted (R7, R29)."""
    if goal.archived_at is None:
        goal.archived_at = timezone.now()
        goal.save(update_fields=["archived_at", "updated_at"])


def create_goal(**fields):
    """Create a goal with status "new" and record that as the first status change (R9)."""
    goal = Goal.objects.create(**fields)
    GoalStatusChange.objects.create(goal=goal, status=goal.status)
    return goal


def add_goal(dimension, title):
    """Add a goal to an area with just a name: a state goal, no description, no date, so it is ongoing (R7, R8)."""
    title = (title or "").strip()
    if not title:
        raise ValueError("Please give the goal a name.")
    return create_goal(dimension=dimension, title=title, kind=Goal.STATE)


def set_status(goal, status):
    """Change a goal's status and remember when (R9). Returns False if nothing changed."""
    if status not in dict(Goal.STATUS_CHOICES):
        raise ValueError("Unknown status.")
    if goal.status == status:
        return False
    goal.status = status
    goal.save(update_fields=["status", "updated_at"])
    GoalStatusChange.objects.create(goal=goal, status=status)
    return True


def add_update(goal, note, current_value=""):
    """Log an update: a dated note and, for a measurable goal, an optional current value (R10)."""
    note = (note or "").strip()
    if not note:
        raise ValueError("Please write what happened.")
    value = None
    text = str(current_value or "").strip().replace(",", ".")
    if text and goal.kind == Goal.MEASURABLE:
        try:
            value = Decimal(text)
        except InvalidOperation:
            raise ValueError("The current value must be a number.")
    return GoalUpdate.objects.create(goal=goal, date=timezone.localdate(), note=note, current_value=value)


def history(goal):
    """Status changes and updates together, newest first (R9, R10)."""
    items = []
    for change in goal.status_changes.all():
        items.append({
            "date": timezone.localdate(change.created_at), "order": change.created_at, "kind": "status",
            "text": f"Status set to {change.get_status_display()}",
        })
    for update in goal.updates.all():
        text = update.note
        if update.current_value is not None:
            text += f" (now {Decimal(update.current_value).normalize():f} {goal.unit})"
        items.append({"date": update.date, "order": update.created_at, "kind": "update", "text": text})
    items.sort(key=lambda i: (i["date"], i["order"]), reverse=True)
    for item in items:
        item["long"] = len(item["text"]) > 70
    return items
