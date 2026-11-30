"""Rules for goals, in plain Python so a future native app could reuse them (R7, R12, R13)."""
from django.utils import timezone

from vision.services import active_dimensions

from .models import Goal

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
            Goal.objects.create(dimension=dimensions[area], title=title, kind=Goal.STATE, state_text=state)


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
