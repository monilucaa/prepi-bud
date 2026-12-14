"""Progress: how consistent the user is, and how the goals are moving (R27, R35 to R44).

Plain Python, no web code. "Today" is the server's local date, as everywhere else.

How the habit numbers are counted (R40):

- A day only counts from the day the habit was adopted, and never after today.
- A daily habit is due every day for its target (1, or more for a counted habit). A weekly habit is due for
  its weekly target, spread over the days of the week that count (so a part week asks for a part of the target).
- Completed is capped at due, so doing extra never hides a missed day.
- A day's square only looks at the daily habits due that day: n achieved out of d due.
"""
import math
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal

from django.utils import timezone

from goals.models import Goal
from habits.checkins import due_habits, today, week_start
from habits.models import Frequency, Habit, HabitLog, LogEntry, Priority
from habits.services import active_habits
from vision.models import Dimension

from .models import RecapDismissal

# key, chip label, weeks back (None is "all"), short label used in sentences
RANGES = [
    ("1", "1 week", 1, "this week"),
    ("4", "4 weeks", 4, "in 4 weeks"),
    ("12", "12 weeks", 12, "in 12 weeks"),
    ("all", "All", None, "overall"),
]
DEFAULT_RANGE = "4"
MOVEMENT_LABEL = {"1": "this week", "4": "in 4 weeks", "12": "in 12 weeks", "all": "since you started"}
MILESTONES = (10, 25, 50, 100)
GOAL_MILESTONES = (25, 50, 75)
ACHIEVED_CARD_DAYS = 28
TOLERANCE = 0.10
PRIORITY_RANK = {Priority.MUST: 0, Priority.GOOD: 1, Priority.NICE: 2}


# State of the screen (which range, which card is open) -----------------------------------------------------------

@dataclass
class State:
    range_key: str = DEFAULT_RANGE
    habit: int = 0
    goal: int = 0
    cal: bool = False
    month: date = None  # first day of the month shown in the calendar, None means this month
    week: date = None  # Monday of the week shown in an open habit, None means this week

    @classmethod
    def from_query(cls, query):
        key = query.get("range", DEFAULT_RANGE)
        month = None
        try:
            year, mon = query.get("month", "").split("-")
            month = date(int(year), int(mon), 1)
        except ValueError:
            pass
        week = None
        try:
            week = week_start(date.fromisoformat(query.get("week", "")))
        except ValueError:
            pass
        return cls(
            week=week,
            range_key=key if key in {r[0] for r in RANGES} else DEFAULT_RANGE,
            habit=int(query.get("habit") or 0) if str(query.get("habit") or "0").isdigit() else 0,
            goal=int(query.get("goal") or 0) if str(query.get("goal") or "0").isdigit() else 0,
            cal=query.get("cal") == "1",
            month=month,
        )

    def url(self, **changes):
        """The link that keeps everything as it is, except for what changes."""
        values = {"range": self.range_key, "habit": self.habit, "goal": self.goal, "cal": self.cal, "month": self.month, "week": self.week}
        values.update(changes)
        parts = []
        if values["range"] != DEFAULT_RANGE:
            parts.append(f"range={values['range']}")
        if values["habit"]:
            parts.append(f"habit={values['habit']}")
        if values["goal"]:
            parts.append(f"goal={values['goal']}")
        if values["cal"]:
            parts.append("cal=1")
        month = values["month"]
        if month and month != today().replace(day=1):
            parts.append(f"month={month:%Y-%m}")
        if values["week"] and values["week"] != week_start(today()):
            parts.append(f"week={values['week']:%Y-%m-%d}")
        return "?" + "&".join(parts) if parts else "?"


# Small helpers ---------------------------------------------------------------------------------------------------

def adopted_on(habit):
    return timezone.localdate(habit.created_at)


def level(done, due):
    """How strongly a square is coloured: none (nothing due), zero, part, most, all."""
    if not due:
        return "none"
    if done == 0:
        return "zero"
    if done >= due:
        return "all"
    return "part" if done / due < 0.5 else "most"


def percent(done, due):
    return round(100 * done / due) if due else None


def band(pct):
    """The colour of a habit's percentage: good from 80%, middling from 50%, low below (R27)."""
    return "good" if pct >= 80 else "mid" if pct >= 50 else "low"


def trend(now, before):
    """How the share changed from the previous period: an arrow and the change, or None when there is nothing to compare."""
    if now is None or before is None:
        return None
    if now > before:
        return {"dir": "up", "text": f"\u25b2 {now - before}%", "label": f"up {now - before} on the previous period"}
    if now < before:
        return {"dir": "down", "text": f"\u25bc {before - now}%", "label": f"down {before - now} on the previous period"}
    return {"dir": "flat", "text": "\u2013 no change", "label": "no change on the previous period"}


def day_label(day):
    return f"{day.day} {day:%b}"


def week_range(start):
    end = start + timedelta(days=6)
    if start.month == end.month:
        return f"{start.day} to {end.day} {end:%b}"
    return f"{start.day} {start:%b} to {end.day} {end:%b}"


def ordinal(n):
    return f"{n}th"


def number(value):
    return f"{Decimal(str(value)).normalize():f}"


def range_start(key):
    """The first day of the chosen range, or None for all time."""
    for k, _label, weeks, _short in RANGES:
        if k == key and weeks:
            return week_start(today()) - timedelta(weeks=weeks - 1)
    return None


# Habit counts -----------------------------------------------------------------------------------------------------

def shown_habits(user):
    """Active, paused and done habits, most important first. Removed ones are not listed (R27)."""
    habits = active_habits(user).filter(status__in=[Habit.ACTIVE, Habit.PAUSED, Habit.DONE])
    return sorted(habits, key=lambda h: (PRIORITY_RANK[h.priority], h.created_at))


def load_logs(habits):
    """{habit pk: {day: count}} for the given habits."""
    logs = {h.pk: {} for h in habits}
    for habit_id, day, count in HabitLog.objects.filter(habit__in=habits).values_list("habit_id", "logged_on", "count"):
        logs[habit_id][day] = count
    return logs


def window(habit, logs, start, end):
    """(completed, due) for one habit between two days, counted week by week (see the module note)."""
    first, last = max(start, adopted_on(habit)), min(end, today())
    by_day = logs.get(habit.pk, {})
    done = due = 0
    day = first
    while day <= last:
        week_end = min(week_start(day) + timedelta(days=6), last)
        days = (week_end - day).days + 1
        if habit.frequency == Frequency.DAILY:
            due += days * habit.times
            done += sum(min(by_day.get(day + timedelta(days=i), 0), habit.times) for i in range(days))
        else:
            week_due = min(habit.times, math.ceil(habit.times * days / 7))
            due += week_due
            done += min(sum(c for d, c in by_day.items() if day <= d <= week_end), week_due)
        day = week_end + timedelta(days=1)
    return done, due


def rate(habits, logs, start, end):
    """(completed, due) over several habits."""
    done = due = 0
    for habit in habits:
        d, u = window(habit, logs, start, end)
        done, due = done + d, due + u
    return done, due


def completion_days(habit, logs):
    """The days on which the habit was completed, oldest first (the basis of the milestones)."""
    need = habit.times if habit.frequency == Frequency.DAILY else 1
    return sorted(d for d, c in logs.get(habit.pk, {}).items() if c >= need)


# Days, week and month ----------------------------------------------------------------------------------------------

def day_cell(habits, logs, day, stars=()):
    """One square: the daily habits achieved out of those due that day (R40)."""
    future = day > today()
    daily = [h for h in habits if h.frequency == Frequency.DAILY and adopted_on(h) <= day]
    n = 0 if future else sum(1 for h in daily if logs.get(h.pk, {}).get(day, 0) >= h.times)
    d = 0 if future else len(daily)
    lv = "future" if future else level(n, d)
    if future:
        label = f"{day_label(day)}: not yet"
    elif d:
        label = f"{day_label(day)}: {n} of {d} habits achieved"
    else:
        label = f"{day_label(day)}: no habits due"
    return {
        "day": day, "iso": day.isoformat(), "number": day.day, "level": lv, "text": f"{n}/{d}" if d and not future else "",
        "label": label, "future": future, "star": day in stars, "is_today": day == today(),
    }


def week_card(habits, logs, stars):
    start = week_start(today())
    cells = [day_cell(habits, logs, start + timedelta(days=i), stars) for i in range(7)]
    for cell in cells:
        cell["letter"] = cell["day"].strftime("%a")[0]
    done, due = rate(habits, logs, start, start + timedelta(days=6))
    last_done, last_due = rate(habits, logs, start - timedelta(days=7), start - timedelta(days=1))
    now, before = percent(done, due), percent(last_done, last_due)
    if now is None:
        comparison = ""
    elif before is None:
        comparison = ""
    elif now > before:
        comparison = f"up {now - before} points"
    elif now == before:
        comparison = "same as last week"
    else:
        comparison = f"last week was {before}%"
    return {"cells": cells, "percent": now, "comparison": comparison}


def first_day(habits):
    return min((adopted_on(h) for h in habits), default=today())


def month_card(habits, logs, state, stars):
    this_month = today().replace(day=1)
    month = state.month or this_month
    month = max(min(month, this_month), first_day(habits).replace(day=1))
    last = (month.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)
    weeks = []
    start = week_start(month)
    while start <= last:
        cells, row_days = [], []
        for i in range(7):
            day = start + timedelta(days=i)
            if month <= day <= last:
                cells.append(day_cell(habits, logs, day, stars))
                row_days.append(day)
            else:
                cells.append(None)
        done, due = rate(habits, logs, row_days[0], row_days[-1]) if row_days else (0, 0)
        total = percent(done, due)
        weeks.append({"cells": cells, "total": f"{total}%" if total is not None else "–", "has_total": total is not None})
        start += timedelta(days=7)
    done, due = rate(habits, logs, month, min(last, today()))
    so_far = percent(done, due)
    prev_month = (month - timedelta(days=1)).replace(day=1)
    next_month = last + timedelta(days=1)
    return {
        "title": f"{month:%B}" + (f" {month.year}" if month.year != today().year else ""), "weeks": weeks,
        "can_prev": month > first_day(habits).replace(day=1), "can_next": month < this_month,
        "prev_url": state.url(month=prev_month, cal=True), "next_url": state.url(month=next_month, cal=True),
        "current_so_far": so_far,
    }


# Habits section ----------------------------------------------------------------------------------------------------

def week_view(habit, logs, state):
    """One calendar week of the habit, day by day with its date, with arrows to the weeks before and after (R27)."""
    this_week = week_start(today())
    first_week = week_start(adopted_on(habit))
    start = max(min(state.week or this_week, this_week), first_week)
    by_day = logs.get(habit.pk, {})
    need = habit.times if habit.frequency == Frequency.DAILY else 1
    days = []
    for i in range(7):
        day = start + timedelta(days=i)
        count = by_day.get(day, 0)
        if day > today():
            lv, label = "future", f"{day:%a} {day_label(day)}: not yet"
        elif day < adopted_on(habit):
            lv, label = "none", f"{day:%a} {day_label(day)}: before this habit"
        elif count >= need:
            lv, label = "all", f"{day:%a} {day_label(day)}: done"
        else:
            lv, label = "zero", f"{day:%a} {day_label(day)}: not done"
        days.append({"level": lv, "letter": day.strftime("%a")[0], "number": day.day, "label": label,
                     "count": str(count) if habit.is_countable and count and lv != "future" else ""})
    return {
        "title": "This week" if start == this_week else week_range(start), "days": days,
        "can_prev": start > first_week, "can_next": start < this_week,
        "prev_url": state.url(habit=habit.pk, week=start - timedelta(days=7)),
        "next_url": state.url(habit=habit.pk, week=start + timedelta(days=7)),
    }


def habit_log(habit):
    """The reasons the user wrote, newest first (R38). A habit with only ticks has no log: the week above says it all."""
    entries = LogEntry.objects.filter(log__habit=habit).select_related("log").order_by("-log__logged_on", "-created_at")[:60]
    return [{"date": day_label(e.log.logged_on), "text": e.text} for e in entries]


def habit_cards(habits, logs, state):
    start = range_start(state.range_key)
    short = next(r[3] for r in RANGES if r[0] == state.range_key)
    cards = []
    for habit in habits:
        done, due = window(habit, logs, start or date.min, today())
        pct = percent(done, due)
        is_open = state.habit == habit.pk
        weeks = next(r[2] for r in RANGES if r[0] == state.range_key)
        before = None
        if start and weeks:
            before = percent(*window(habit, logs, start - timedelta(weeks=weeks), start - timedelta(days=1)))
        card = {
            "habit": habit, "name": habit.name, "open": is_open,
            "sub": f"{pct}% {short}" if pct is not None else habit.target_text,
            "pct": pct, "short": short, "band": band(pct) if pct is not None else "", "trend": trend(pct, before),
            "url": state.url(habit=0 if is_open else habit.pk, week=None),
        }
        if is_open:
            card.update({
                "summary": f"{habit.target_text} · {done} of {due} {short}" if due else habit.target_text,
                "week": week_view(habit, logs, state), "has_log": habit.has_entries, "log": habit_log(habit) if habit.has_entries else [],
            })
        cards.append(card)
    return cards


# Goals section -----------------------------------------------------------------------------------------------------

def _start_value(goal, updates):
    if goal.start_value is not None:
        return goal.start_value
    first = next((u for u in reversed(updates) if u.current_value is not None), None)
    return first.current_value if first else None


def goal_progress(goal, as_of=None):
    """Progress from 0 to 1 and beyond, or None when the goal has no number to measure by (R37)."""
    if goal.kind != Goal.MEASURABLE or goal.target_value is None:
        return None
    updates = [u for u in goal.updates.all() if u.current_value is not None]
    start = _start_value(goal, updates)
    if start is None or start == goal.target_value:
        return None
    seen = [u for u in updates if as_of is None or u.date <= as_of]
    latest = seen[0].current_value if seen else start  # updates are newest first
    return float((latest - start) / (goal.target_value - start))


def goal_latest(goal):
    updates = [u for u in goal.updates.all() if u.current_value is not None]
    return updates[0].current_value if updates else goal.start_value


def achieved_on(goal):
    change = goal.status_changes.filter(status=Goal.ACHIEVED).first()
    return timezone.localdate(change.created_at if change else goal.updated_at)


def on_track_label(goal, progress):
    """"ahead", "on track" or "behind", for a goal with a start, a target and a target date (see the spec)."""
    if progress is None or not goal.target_date:
        return ""
    began = timezone.localdate(goal.created_at)
    total = (goal.target_date - began).days
    share = 1.0 if total <= 0 or today() >= goal.target_date else (today() - began).days / total
    if progress > share:
        return "ahead"
    return "on track" if progress >= share - TOLERANCE else "behind"


def is_scored(goal):
    """New, in progress or achieved, with enough to measure by (see the spec)."""
    if goal.status == Goal.ACHIEVED:
        return True
    return (goal.status in (Goal.NEW, Goal.IN_PROGRESS) and goal.kind == Goal.MEASURABLE
            and goal.target_value is not None and goal.target_date is not None and goal_progress(goal) is not None)


def goal_view(goal, state):
    is_open = state.goal == goal.pk
    progress = goal_progress(goal)
    label = on_track_label(goal, progress)
    view = {"goal": goal, "title": goal.title, "open": is_open, "url": state.url(goal=0 if is_open else goal.pk),
            "achieved": goal.status == Goal.ACHIEVED, "has_bar": False, "pct": 0, "label": label,
            "updates": [{"date": day_label(u.date), "text": u.note} for u in goal.updates.all()[:10]]}
    if goal.status == Goal.ACHIEVED:
        days = (achieved_on(goal) - timezone.localdate(goal.created_at)).days
        view.update(has_bar=True, pct=100, text=f"Achieved on {day_label(achieved_on(goal))}, {days} days from start")
    elif goal.status in (Goal.PAUSED, Goal.DROPPED):
        view["text"] = goal.get_status_display()
    elif progress is not None:
        pct = max(0, min(100, round(100 * progress)))
        start = _start_value(goal, list(goal.updates.all()))
        unit = f" {goal.unit}" if goal.unit else ""
        parts = [f"{pct}%", f"{number(start)} to {number(goal.target_value)}{unit}, now {number(goal_latest(goal))}{unit}"]
        began = range_start(state.range_key)
        before = goal_progress(goal, as_of=began - timedelta(days=1)) if began else 0.0
        before = 0.0 if before is None else before
        points = round(100 * (progress - before))
        movement = MOVEMENT_LABEL[state.range_key]
        parts.append(f"up {points} points {movement}" if points > 0 else f"down {-points} points {movement}" if points < 0 else f"no change {movement}")
        if label:
            parts.append(label)
        view.update(has_bar=True, pct=pct, text=" · ".join(parts))
    else:
        latest = goal.updates.first()
        view["text"] = f"No number for this goal. Latest update: {day_label(latest.date)}" if latest else "No number for this goal. No updates yet."
    return view


def goals_section(user, state):
    goals = Goal.objects.filter(dimension__user=user, dimension__archived_at__isnull=True, archived_at__isnull=True)
    goals = goals.select_related("dimension").prefetch_related("updates").order_by("dimension__position", "id")
    goals = list(goals)
    scored = [g for g in goals if is_scored(g)]
    ok = [g for g in scored if g.status == Goal.ACHIEVED or on_track_label(g, goal_progress(g)) in ("ahead", "on track")]
    count = lambda status: sum(1 for g in goals if g.status == status)  # noqa: E731
    areas = []
    for goal in goals:
        if not areas or areas[-1]["name"] != goal.dimension.name:
            areas.append({"name": goal.dimension.name, "goals": []})
        areas[-1]["goals"].append(goal_view(goal, state))
    return {
        "areas": areas, "scored": len(scored),
        "headline": f"{len(ok)} / {len(scored)} goals achieved or on track" if scored else "",
        "counts": (f"{count(Goal.NEW)} new · {count(Goal.IN_PROGRESS)} in progress · {count(Goal.ACHIEVED)} achieved · "
                   f"{count(Goal.PAUSED)} paused · {count(Goal.DROPPED)} dropped"),
        "stars": {achieved_on(g) for g in goals if g.status == Goal.ACHIEVED},
        "goals": goals,
    }


# Highlights (R36, R41, R42) -----------------------------------------------------------------------------------------

def goal_milestones(goals):
    """A measurable goal passing 25, 50 and 75 percent, on the day of the update that did it."""
    out = []
    for goal in goals:
        if goal.status in (Goal.PAUSED, Goal.DROPPED) or goal_progress(goal) is None:
            continue
        for threshold in GOAL_MILESTONES:
            for update in sorted(goal.updates.all(), key=lambda u: (u.date, u.id)):
                if update.current_value is not None and goal_progress(goal, as_of=update.date) >= threshold / 100:
                    out.append({"day": update.date, "title": f"{goal.title} passed {threshold}%"})
                    break
    return out


def best_week(habits, logs):
    """The calendar week with the best consistency, when there are at least two weeks to compare."""
    weeks = []
    start = week_start(first_day(habits))
    while start <= today():
        done, due = rate(habits, logs, start, start + timedelta(days=6))
        if due:
            weeks.append((done / due, start))
        start += timedelta(days=7)
    if len(weeks) < 2:
        return None
    best = max(weeks)
    return best[1] if best[0] > 0 else None


def highlights(habits, logs, goals, state):
    since = range_start(state.range_key)
    in_range = lambda day: since is None or day >= since  # noqa: E731
    rows = []
    for habit in habits:
        days = completion_days(habit, logs)
        for n in MILESTONES:
            if len(days) >= n and in_range(days[n - 1]):
                rows.append({"day": days[n - 1], "title": f"{ordinal(n)} {habit.name}"})
        start = week_start(adopted_on(habit))
        while start + timedelta(days=6) <= today():
            done, due = window(habit, logs, start, start + timedelta(days=6))
            if due and done >= due and adopted_on(habit) <= start:
                if in_range(start + timedelta(days=6)):
                    rows.append({"day": start + timedelta(days=6), "title": f"First full week: {habit.name}"})
                break
            start += timedelta(days=7)
    rows += [r for r in goal_milestones(goals) if in_range(r["day"])]
    rows.sort(key=lambda r: r["day"], reverse=True)
    items = [{"title": r["title"], "meta": day_label(r["day"]), "muted": False} for r in rows]
    best = best_week(habits, logs)
    if best and in_range(best + timedelta(days=6)):
        items.insert(0, {"title": "Best week so far", "meta": "This week" if best == week_start(today()) else week_range(best), "muted": False})
    upcoming = []
    for habit in habits:
        count = len(completion_days(habit, logs))
        target = next((n for n in MILESTONES if n > count), None)
        if count and target:
            upcoming.append((target - count, habit.name, target, count))
    if upcoming:
        _gap, name, target, count = min(upcoming)
        items.append({"title": f"Next: {ordinal(target)} {name}", "meta": f"{count} of {target}", "muted": True})
    card = None
    cutoff = today() - timedelta(days=ACHIEVED_CARD_DAYS)
    for goal in sorted((g for g in goals if g.status == Goal.ACHIEVED), key=achieved_on, reverse=True):
        if achieved_on(goal) >= cutoff:
            days = (achieved_on(goal) - timezone.localdate(goal.created_at)).days
            card = {"title": goal.title, "meta": f"{goal.dimension.name} · {day_label(achieved_on(goal))} · {days} days from start"}
            break
    return {"card": card, "items": items, "show": bool(card or items)}


# Weekly review (R43) ------------------------------------------------------------------------------------------------

def weekly_review(user, habits, logs):
    """On Sunday and the day after, a short look back at the week that just ended, until it is dismissed."""
    weekday = today().weekday()
    if weekday == 6:
        start = week_start(today())
    elif weekday == 0:
        start = week_start(today()) - timedelta(days=7)
    else:
        return None
    if RecapDismissal.objects.filter(user=user, week_start=start).exists():
        return None
    end = start + timedelta(days=6)
    check_offs = sum(c for h in habits for d, c in logs.get(h.pk, {}).items() if start <= d <= end)
    review = {"week": start.isoformat(), "range": week_range(start), "check_offs": check_offs, "text": ""}
    if not check_offs:
        review["text"] = "A quiet week, and that is fine. One check-off today is a good way to begin."
        return review
    best = None
    for habit in habits:
        done, due = window(habit, logs, start, end)
        if due and (best is None or (done / due, -PRIORITY_RANK[habit.priority]) > best[0]):
            best = ((done / due, -PRIORITY_RANK[habit.priority]), habit, done, due)
    done, due = rate(habits, logs, start, end)
    share = done / due if due else 0
    kind = ("A strong week. Well done!" if share >= 0.9 else
            "A steady week with a good rhythm." if share >= 0.6 else
            "Every check-off counts. A fresh week is a fresh start.")
    text = f"{check_offs} check-off{'s' if check_offs != 1 else ''}"
    if best:
        text += f", and {best[1].name} went best, {best[2]} of {best[3]}"
    review["text"] = f"{text}. {kind}"
    return review


def dismiss_review(user, week):
    RecapDismissal.objects.get_or_create(user=user, week_start=week)


# Everything on the screen -------------------------------------------------------------------------------------------

def build(user, state):
    habits = shown_habits(user)
    logs = load_logs(habits)
    goals = goals_section(user, state)
    counted = [h for h in due_habits(user)]
    has_data = any(logs[h.pk] for h in habits)
    ctx = {
        "state": state, "goals_section": goals, "has_habits": bool(habits), "has_data": has_data,
        "ranges": [{"key": k, "label": label, "on": k == state.range_key, "url": state.url(range=k)} for k, label, _w, _s in RANGES],
    }
    if has_data:
        ctx.update({
            "recap": weekly_review(user, habits, logs),
            "week": week_card(counted, logs, goals["stars"]),
            "month": month_card(counted, logs, state, goals["stars"]),
            "cal_url": state.url(cal=not state.cal),
            "highlights": highlights(habits, logs, goals["goals"], state),
            "habit_cards": habit_cards(habits, logs, state),
        })
    return ctx
