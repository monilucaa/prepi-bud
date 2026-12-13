"""Rules for habits, in plain Python (R14 to R16, R33)."""
from django.utils import timezone

from goals.models import Goal

from .models import Frequency, Habit, HabitStatusChange, HabitTemplate, Priority, target_text


def _start(habit):
    HabitStatusChange.objects.create(habit=habit, status=habit.status)
    return habit


def active_habits(user):
    return Habit.objects.filter(user=user, archived_at__isnull=True).select_related("goal", "template")


def available_goals(user):
    return Goal.objects.filter(dimension__user=user, archived_at__isnull=True).order_by("dimension__position", "id")


def sample_goal_for(user, template):
    """The user's own goal that a predefined habit belongs with, if they still have it."""
    if not template.sample_goal_title:
        return None
    return available_goals(user).filter(title=template.sample_goal_title).first()


def _default_times(template, frequency):
    return 1 if frequency == Frequency.DAILY else template.target


def adopt(user, template, frequency=None):
    """Adopt a predefined habit: it starts active, linked to its sample goal when there is one (R16, R33)."""
    existing = active_habits(user).filter(template=template).first()
    if existing:
        return existing
    frequency = frequency if frequency in dict(Frequency.CHOICES) else template.frequency
    habit = Habit.objects.create(
        user=user, template=template, goal=sample_goal_for(user, template), name=template.name,
        description=template.description, priority=template.priority, frequency=frequency,
        times=_default_times(template, frequency),
    )
    return _start(habit)


def create_habit(user, **fields):
    """Create a custom habit. It starts active (R14, R33)."""
    return _start(Habit.objects.create(user=user, **fields))


def set_status(habit, status):
    """Pause, resume, finish, stop or undo, and remember when (R33). Returns False if nothing changed."""
    if status not in dict(Habit.STATUS_CHOICES):
        raise ValueError("Unknown status.")
    if habit.status == status:
        return False
    habit.status = status
    habit.save(update_fields=["status", "updated_at"])
    HabitStatusChange.objects.create(habit=habit, status=status)
    return True


def archive_habit(habit):
    """Remove a habit from view without deleting it (R15, R29)."""
    habit.archived_at = timezone.now()
    habit.save(update_fields=["archived_at", "updated_at"])


def cards(user, opened=""):
    """Every predefined habit (adopted or not) followed by the user's own habits, ready to show.

    The card whose key matches `opened` starts open."""
    habits = list(active_habits(user))
    by_template = {h.template_id: h for h in habits if h.template_id}

    def mode(key):
        return "open" if key == opened else "closed"

    items = []
    for template in HabitTemplate.objects.prefetch_related("evidence"):
        habit = by_template.get(template.pk)
        key = f"h{habit.pk}" if habit else f"t{template.pk}"
        items.append(card(template=template, habit=habit, user=user, mode=mode(key)))
    items += [card(template=None, habit=h, user=user, mode=mode(f"h{h.pk}")) for h in habits if not h.template_id]
    return items


def card(template, habit, user=None, mode="closed", form=None):
    """One habit as the list shows it. A predefined habit nobody adopted yet has no record (R33).

    mode is closed (title and frequency), open (everything, editable in place) or remove (asking first)."""
    if habit is None:
        times = _default_times(template, template.frequency)
        goal = sample_goal_for(user, template) if user else None
        return {
            "key": f"t{template.pk}", "mode": mode, "template": template, "habit": None, "name": template.name,
            "description": template.description, "goal": goal, "priority": template.priority,
            "frequency": template.frequency, "times": times, "status": "new",
            "target": target_text(template.frequency, times),
            "evidence": list(template.evidence.all()), "form": None, "history": [],
        }
    if mode == "open" and form is None:
        from .forms import HabitForm

        form = HabitForm(instance=habit, user=habit.user)
    return {
        "key": f"h{habit.pk}", "mode": mode, "template": habit.template, "habit": habit, "name": habit.name,
        "description": habit.description, "goal": habit.goal, "priority": habit.priority,
        "frequency": habit.frequency, "times": habit.times, "status": habit.status, "target": habit.target_text,
        "evidence": list(habit.template.evidence.all()) if habit.template_id else [],
        "form": form, "history": history(habit) if mode == "open" else [],
    }


def history(habit):
    return [{"date": timezone.localdate(c.created_at), "text": f"Status set to {c.get_status_display()}"}
            for c in reversed(list(habit.status_changes.all()))]
