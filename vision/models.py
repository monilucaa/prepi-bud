from django.db import models

from core.models import TimeStamped, User


class IdentityVersion(TimeStamped):
    """One saved version of the identity statement. The newest one is current (R3, R6)."""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="identity_versions")
    statement = models.TextField()

    class Meta:
        ordering = ["-created_at", "-id"]


class Dimension(TimeStamped):
    """An area of life in the user's vision. Removing one archives it (R4, R29)."""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="dimensions")
    name = models.CharField(max_length=100)
    position = models.PositiveIntegerField(default=0)
    archived_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["position", "id"]

    @property
    def active_goals(self):
        """The goals in this area that have not been removed (R7)."""
        return self.goals.filter(archived_at__isnull=True)


class DimensionVersion(TimeStamped):
    """One saved version of an area's description. The newest one is current (R5, R6)."""

    dimension = models.ForeignKey(Dimension, on_delete=models.CASCADE, related_name="versions")
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at", "-id"]
