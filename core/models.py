from django.db import models


class TimeStamped(models.Model):
    """Every record stores when it was created and last changed (R30)."""

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class User(TimeStamped):
    """The person using PrepiBud. There is one default user in the MVP (no sign-in)."""

    email = models.CharField(max_length=254, blank=True)
    display_name = models.CharField(max_length=100, blank=True)
    onboarding_completed_at = models.DateTimeField(null=True, blank=True)

    @property
    def has_completed_onboarding(self):
        return self.onboarding_completed_at is not None


class RecapDismissal(TimeStamped):
    """The user closed the weekly review of the week that started on this Monday (R43)."""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="recap_dismissals")
    week_start = models.DateField()

    class Meta:
        constraints = [models.UniqueConstraint(fields=["user", "week_start"], name="one_dismissal_per_week")]
