"""Today's plan: what is due, checking habits off, gratitude notes and closing the day (R21 to R26, R34).

Plain Python, no web code. "Today" is the local date of the server, which is the user's in the MVP.
"""
from datetime import timedelta

from django.db import transaction
from django.utils import timezone

from goals.models import Goal

from .models import DayClosure, Frequency, Habit, HabitLog, LogEntry, Priority
from .services import active_habits

GRATITUDE_SUGGESTION = 3
HIDDEN_GOAL_STATUSES = (Goal.PAUSED, Goal.DROPPED)


def today():
    return timezone.localdate()


def week_start(day):
    """Weeks start on Monday (R23)."""
    return day - timedelta(days=day.weekday())


def clamp_day(day):
    """A missing or future day means today (R21)."""
    return day if day and day <= today() else today()


def _check_day(day):
    if day > today():
        raise ValueError("Future days cannot be marked.")


def due_habits(user):
    """Active habits for the plan. A habit whose goal is paused, dropped or removed steps aside (R13, R33)."""
    rank = {Priority.MUST: 0, Priority.GOOD: 1, Priority.NICE: 2}
    habits = [
        h for h in active_habits(user).filter(status=Habit.ACTIVE)
        if not h.goal or (h.goal.archived_at is None and h.goal.status not in HIDDEN_GOAL_STATUSES)
    ]
    return sorted(habits, key=lambda h: (rank[h.priority], h.created_at))


def _log(habit, day, create=False):
    if create:
        log, _ = HabitLog.objects.get_or_create(habit=habit, logged_on=day)
        return log
    return HabitLog.objects.filter(habit=habit, logged_on=day).first()


def set_done(habit, day, done):
    """One tap marks a habit done for a day, a second undoes it (R21)."""
    _check_day(day)
    log = _log(habit, day, create=True)
    log.count = 1 if done else 0
    if done:
        log.not_met = False
    log.save(update_fields=["count", "not_met", "updated_at"])
    return log


def toggle(habit, day):
    log = _log(habit, day)
    return set_done(habit, day, not (log and log.count > 0))


def can_mark_not_met(habit):
    """Only a habit ticked once a day can be answered with "no": not a counted, weekly or written one (R21)."""
    return habit.frequency == Frequency.DAILY and not habit.is_countable and not habit.has_entries


def toggle_not_met(habit, day):
    """"No, I have not met this today". It replaces a tick, and a second press takes it back (R21)."""
    _check_day(day)
    if not can_mark_not_met(habit):
        raise ValueError("This habit cannot be marked as not met.")
    log = _log(habit, day, create=True)
    log.not_met = not log.not_met
    if log.not_met:
        log.count = 0
    log.save(update_fields=["count", "not_met", "updated_at"])
    return log


def adjust(habit, day, delta):
    """+ and - for a counted habit, never below zero."""
    _check_day(day)
    log = _log(habit, day, create=True)
    log.count = max(0, log.count + delta)
    log.save(update_fields=["count", "updated_at"])
    return log


def add_entry(habit, day, text):
    """Save one reason immediately, with its date (R22)."""
    _check_day(day)
    text = (text or "").strip()
    if not text:
        raise ValueError("Please write something first.")
    return LogEntry.objects.create(log=_log(habit, day, create=True), text=text)


def _entry(user, pk):
    return LogEntry.objects.select_related("log__habit").get(pk=pk, log__habit__user=user)


def update_entry(user, pk, text):
    entry = _entry(user, pk)
    text = (text or "").strip()
    if not text:
        raise ValueError("Please write something first.")
    entry.text = text
    entry.save(update_fields=["text", "updated_at"])
    return entry


def remove_entry(user, pk):
    entry = _entry(user, pk)
    habit, day = entry.log.habit, entry.log.logged_on
    entry.delete()
    return habit, day


def toggle_closure(user, day):
    """Close the day, or reopen it with a second press (R34)."""
    _check_day(day)
    closure = DayClosure.objects.filter(user=user, day=day).first()
    if closure:
        closure.delete()
        return False
    DayClosure.objects.create(user=user, day=day)
    return True


def _counts(habits, start, end):
    """Counts per habit per day between two dates."""
    result = {h.pk: {} for h in habits}
    for log in HabitLog.objects.filter(habit__in=habits, logged_on__range=(start, end)).prefetch_related("entries"):
        result[log.habit_id][log.logged_on] = log
    return result


def plan(user, day):
    """Everything Today's plan shows for one day (R23 to R26, R34)."""
    habits = due_habits(user)
    start = week_start(day)
    logs = _counts(habits, start, start + timedelta(days=6))
    daily, weekly = [], []
    for habit in habits:
        by_day = logs[habit.pk]
        log = by_day.get(day)
        count = log.count if log else 0
        item = {
            "habit": habit, "goal": habit.goal, "count": count, "countable": habit.is_countable,
            "entries": list(log.entries.all()) if log and habit.has_entries else [],
            "has_entries": habit.has_entries,
            "can_not_met": can_mark_not_met(habit), "not_met": bool(log and log.not_met and count == 0),
        }
        if habit.frequency == Frequency.DAILY:
            item["done"] = count >= (habit.times if habit.is_countable else 1)
            item["progress"] = f"{count} of {habit.times} today" if habit.is_countable else ("Not met" if item["not_met"] else "")
            if habit.has_entries:
                item["entries_label"] = f"{len(item['entries'])} of {GRATITUDE_SUGGESTION}"
            daily.append(item)
        else:
            total = sum(l.count for l in by_day.values())
            item["week_total"] = total
            item["done"] = count > 0 if not habit.is_countable else False
            item["reached"] = total >= habit.times
            item["progress"] = f"{total} of {habit.times} this week"
            weekly.append(item)
    closed = set(DayClosure.objects.filter(user=user, day__range=(start, start + timedelta(days=6))).values_list("day", flat=True))
    strip = []
    for i in range(7):
        d = start + timedelta(days=i)
        strip.append({"day": d, "label": d.strftime("%a"), "iso": d.isoformat(), "future": d > today(), "selected": d == day,
                      "closed": d in closed, "is_today": d == today()})
    return {
        "day": day, "iso": day.isoformat(), "is_today": day == today(), "daily": daily, "weekly": weekly,
        "weekly_summary": " · ".join(f"{i['habit'].name} {i['week_total']} of {i['habit'].times}" for i in weekly),
        "strip": strip, "closed": day in closed, "has_habits": bool(habits),
    }
