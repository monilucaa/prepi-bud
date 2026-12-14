from django.db import models

from core.models import TimeStamped, User
from goals.models import Goal


class Priority:
    """P0 matters most, P2 is nice to have (R14)."""

    MUST = "must"
    GOOD = "good"
    NICE = "nice"
    CHOICES = [(MUST, "P0"), (GOOD, "P1"), (NICE, "P2")]


class Frequency:
    DAILY = "daily"
    WEEKLY = "weekly"
    CHOICES = [(DAILY, "Daily"), (WEEKLY, "Weekly")]


def target_text(frequency, times):
    """How often, in words: "Every day", "2 times a day", "30 times a week"."""
    unit = "day" if frequency == Frequency.DAILY else "week"
    if frequency == Frequency.DAILY and times == 1:
        return "Every day"
    return f"{times} time{'s' if times != 1 else ''} a {unit}"


class HabitTemplate(TimeStamped):
    """A predefined habit, stored as a record rather than in the code (R15)."""

    key = models.SlugField(unique=True)
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    priority = models.CharField(max_length=8, choices=Priority.CHOICES, default=Priority.GOOD)
    frequency = models.CharField(max_length=8, choices=Frequency.CHOICES, default=Frequency.DAILY)
    target = models.PositiveSmallIntegerField(default=3, help_text="Times a week when the habit is weekly.")
    sample_goal_title = models.CharField(max_length=200, blank=True)
    position = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["position", "id"]

    def __str__(self):
        return self.name


class HabitEvidence(TimeStamped):
    """Why a predefined habit matters: a source, what it says and what it cannot tell us (R17 to R19)."""

    template = models.ForeignKey(HabitTemplate, on_delete=models.CASCADE, related_name="evidence")
    position = models.PositiveSmallIntegerField(default=0)
    title = models.CharField(max_length=200)
    url = models.URLField(blank=True)
    summary = models.TextField()
    limitation = models.TextField(blank=True)

    class Meta:
        ordering = ["position", "id"]


class Habit(TimeStamped):
    """One thing the user repeats (R14, R15). A goal is optional. Removing a habit archives it (R29)."""

    ACTIVE = "active"
    PAUSED = "paused"
    DONE = "done"
    CANCELLED = "cancelled"
    STATUS_CHOICES = [(ACTIVE, "Active"), (PAUSED, "Paused"), (DONE, "Done"), (CANCELLED, "Cancelled")]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="habits")
    goal = models.ForeignKey(Goal, null=True, blank=True, on_delete=models.SET_NULL, related_name="habits")
    template = models.ForeignKey(HabitTemplate, null=True, blank=True, on_delete=models.SET_NULL, related_name="habits")
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    priority = models.CharField(max_length=8, choices=Priority.CHOICES, default=Priority.GOOD)
    frequency = models.CharField(max_length=8, choices=Frequency.CHOICES, default=Frequency.DAILY)
    times = models.PositiveSmallIntegerField(default=1, help_text="Target number of times per day or per week.")
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=ACTIVE)
    archived_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["created_at", "id"]

    @property
    def target_text(self):
        return target_text(self.frequency, self.times)

    @property
    def is_countable(self):
        """A habit that needs more than one tap a day, or more than seven a week, is counted with + and -."""
        return (self.frequency == Frequency.DAILY and self.times > 1) or (self.frequency == Frequency.WEEKLY and self.times > 7)

    @property
    def has_entries(self):
        """Only the gratefulness habit asks for written reasons (R22)."""
        return bool(self.template_id) and self.template.key == "gratefulness"


class HabitStatusChange(TimeStamped):
    """Each status change is saved with its date, and the history stays (R33)."""

    habit = models.ForeignKey(Habit, on_delete=models.CASCADE, related_name="status_changes")
    status = models.CharField(max_length=10, choices=Habit.STATUS_CHOICES)

    class Meta:
        ordering = ["created_at", "id"]


class HabitLog(TimeStamped):
    """What was done on one day for one habit (R21, R23). count is 1 for a tick, or more for a counted habit."""

    habit = models.ForeignKey(Habit, on_delete=models.CASCADE, related_name="logs")
    logged_on = models.DateField()
    count = models.PositiveIntegerField(default=0)
    # The user said "no, not today" for a habit that is ticked once a day. It is not the same as not answering (R21).
    not_met = models.BooleanField(default=False)

    class Meta:
        ordering = ["-logged_on"]
        constraints = [models.UniqueConstraint(fields=["habit", "logged_on"], name="one_log_per_habit_per_day")]


class LogEntry(TimeStamped):
    """A short note on a habit's day, such as one reason to be grateful (R22)."""

    log = models.ForeignKey(HabitLog, on_delete=models.CASCADE, related_name="entries")
    text = models.TextField()

    class Meta:
        ordering = ["created_at", "id"]


class DayClosure(TimeStamped):
    """The user pressed "Done for today" for this day (R34)."""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="day_closures")
    day = models.DateField()

    class Meta:
        constraints = [models.UniqueConstraint(fields=["user", "day"], name="one_closure_per_day")]
