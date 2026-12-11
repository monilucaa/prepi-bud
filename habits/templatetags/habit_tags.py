from django import template

from habits.models import Priority

register = template.Library()
CODES = dict(Priority.CHOICES)


@register.filter
def priority_code(value):
    """must, good, nice -> P0, P1, P2."""
    return CODES.get(value, "")

