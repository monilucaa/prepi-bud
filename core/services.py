"""Plain-Python rules shared by the whole app (no web code here)."""
from django.utils import timezone

from .models import User


def get_default_user():
    """The one user of the MVP. All data hangs off this record."""
    user = User.objects.order_by("id").first()
    if user is None:
        user = User.objects.create()
    return user


def complete_onboarding(user):
    """Record that the user has finished setting up (R1). Safe to call twice."""
    if user.onboarding_completed_at is None:
        user.onboarding_completed_at = timezone.now()
        user.save(update_fields=["onboarding_completed_at", "updated_at"])
    return user
