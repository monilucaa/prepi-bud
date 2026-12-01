from decimal import Decimal

from django.db import models

from core.models import TimeStamped
from vision.models import Dimension


class Goal(TimeStamped):
    """Something the user wants to work towards in one area of life (R7, R8, R9).

    A goal is either measurable (a unit, with optional start, target and date)
    or a state, described in free text. Removing a goal archives it (R29).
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
    description = models.TextField(blank=True)
    kind = models.CharField(max_length=12, choices=KIND_CHOICES, default=MEASURABLE)
    unit = models.CharField(max_length=40, blank=True)
    start_value = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    target_value = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    target_date = models.DateField(null=True, blank=True)
    state_text = models.TextField(blank=True)
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default=NEW)
    archived_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.title

    @property
    def target_summary(self):
        """One line about what the user is aiming for, such as "From 52 kg to 50 kg by 31 March 2027"."""
        if self.kind == self.STATE:
            return self.state_text

        def number(value):
            return f"{Decimal(str(value)).normalize():f}"

        if self.start_value is not None and self.target_value is not None:
            text = f"From {number(self.start_value)} {self.unit} to {number(self.target_value)} {self.unit}"
        elif self.target_value is not None:
            text = f"Reach {number(self.target_value)} {self.unit}"
        elif self.start_value is not None:
            text = f"Start at {number(self.start_value)} {self.unit}"
        else:
            text = f"Measured in {self.unit}"
        if self.target_date:
            text += f" by {self.target_date.day} {self.target_date:%B %Y}"
        return text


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
