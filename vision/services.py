"""Rules for the identity statement and the areas of life (R3 to R6). No web code here."""
from django.utils import timezone

from .models import Dimension, DimensionVersion, IdentityVersion

DEFAULT_DIMENSIONS = [
    "Physical health and energy",
    "Mental and emotional wellbeing",
    "Relationships and community",
    "Career and finances",
    "Learning and growth",
    "Hobbies, play and joy",
    "Lifestyle",
]


# Identity -------------------------------------------------------------------

def current_identity(user):
    """The newest identity statement, or an empty string if none was written yet."""
    version = user.identity_versions.first()
    return version.statement if version else ""


def save_identity(user, statement):
    """Save a new dated version. Nothing is saved if the text is empty or unchanged (R6)."""
    statement = (statement or "").strip()
    if not statement or statement == current_identity(user):
        return None
    return IdentityVersion.objects.create(user=user, statement=statement)


# Areas of life --------------------------------------------------------------

def ensure_default_dimensions(user):
    """First time only: suggest the seven areas. The user can rename, remove or add (R4)."""
    if user.dimensions.exists():
        return
    for position, name in enumerate(DEFAULT_DIMENSIONS):
        Dimension.objects.create(user=user, name=name, position=position)


def active_dimensions(user):
    return user.dimensions.filter(archived_at__isnull=True)


def add_dimension(user, name):
    name = (name or "").strip()
    if not name:
        raise ValueError("Please give the area a name.")
    last = user.dimensions.order_by("-position").first()
    position = last.position + 1 if last else 0
    return Dimension.objects.create(user=user, name=name, position=position)


def rename_dimension(dimension, name):
    name = (name or "").strip()
    if not name:
        raise ValueError("Please give the area a name.")
    dimension.name = name
    dimension.save(update_fields=["name", "updated_at"])
    return dimension


def archive_dimension(dimension):
    """Remove an area from view. Its history is kept (R29)."""
    dimension.archived_at = timezone.now()
    dimension.save(update_fields=["archived_at", "updated_at"])
    return dimension


def current_description(dimension):
    version = dimension.versions.first()
    return version.description if version else ""


def save_description(dimension, description):
    """Save a new dated version of the description. Unchanged text saves nothing (R6)."""
    description = (description or "").strip()
    if description == current_description(dimension):
        return None
    return DimensionVersion.objects.create(dimension=dimension, description=description)
