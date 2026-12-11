from decimal import Decimal

from django.db import models

from core.models import TimeStamped
from vision.models import Dimension


class Goal(TimeStamped):
    """Something the user wants to work towards in one area of life (R7, R8, R9).

    The description says what state the user wants to reach. A goal is either
    measurable (a unit, with an optional start and target) or a state, which
    needs nothing more than the description. Any goal can have a target date;
    with none, it is ongoing. Removing a goal archives it (R29).
    """

    MEASURABLE = "measurable"
    STATE = "state"
    KIND_CHOICES = [(MEASURABLE, "A number"), (STATE, "A state")]

    NEW = "new"
    IN_PROGRESS = "in_progress"
    ACHIEVED = "achieved"
    PAUSED = "paused"
    DROPPED = "dropped"
    STATUS_CHOICES = [
        (NEW, "New"),
        (IN_PROGRESS, "In progress"),
        (ACHIEVED, "Achieved"),
        (PAUSED, "Paused"),
        (DROPPED, "Dropped"),
    ]

    dimension = models.ForeignKey(Dimension, on_delete=models.CASCADE, related_name="goals")
    title = models.CharField(max_length=200)
    # Describes the state the user wants to reach. Optional (R7).
    description = models.TextField(blank=True)
    # Whether the user will know by a number (unit, start, target) or just by the state described above (R8).
    kind = models.CharField(max_length=12, choices=KIND_CHOICES, default=MEASURABLE)
    unit = models.CharField(max_length=40, blank=True)
    start_value = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    target_value = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    target_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default=NEW)
    archived_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.title

    @property
    def measure_summary(self):
        """What the number goal measures, such as "From 52 kg to 50 kg". Empty for a state goal (R8)."""
        if self.kind != self.MEASURABLE:
            return ""

        def number(value):
            return f"{Decimal(str(value)).normalize():f}"

        if self.start_value is not None and self.target_value is not None:
            return f"From {number(self.start_value)} {self.unit} to {number(self.target_value)} {self.unit}"
        if self.target_value is not None:
            return f"Reach {number(self.target_value)} {self.unit}"
        if self.start_value is not None:
            return f"Start at {number(self.start_value)} {self.unit}"
        return f"Measured in {self.unit}"

    @property
    def when_summary(self):
        """"By 31 March 2027", or "Ongoing" when there is no target date (R8)."""
        if self.target_date:
            return f"By {self.target_date.day} {self.target_date:%B %Y}"
        return "Ongoing"

    @property
    def habit_count(self):
        """How many of the user's active habits support this goal."""
        return self.habits.filter(archived_at__isnull=True, status="active").count()


class GoalStatusChange(TimeStamped):
    """A dated record of a goal getting a status. The newest one matches the goal's status (R9)."""

    goal = models.ForeignKey(Goal, on_delete=models.CASCADE, related_name="status_changes")
    status = models.CharField(max_length=12, choices=Goal.STATUS_CHOICES)

    class Meta:
        ordering = ["-created_at", "-id"]


class GoalUpdate(TimeStamped):
    """A note about progress on a goal, with an optional current value for measurable goals (R10)."""

    goal = models.ForeignKey(Goal, on_delete=models.CASCADE, related_name="updates")
    date = models.DateField()
    note = models.TextField()
    current_value = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)

    class Meta:
        ordering = ["-date", "-id"]
