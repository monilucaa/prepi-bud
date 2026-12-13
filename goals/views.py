from django.http import HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from core.navigation import back_url
from core.services import get_default_user
from vision import services as vision_services
from vision.models import Dimension

from . import services
from .forms import GoalForm
from .models import Goal


def _goal_or_404(user, pk):
    return get_object_or_404(Goal, pk=pk, dimension__user=user, archived_at__isnull=True)


def _vision_url(user, dimension=None):
    """Where goals are seen: the setup step during setup, My vision afterwards. The area stays open."""
    name = "vision:my-vision" if user.has_completed_onboarding else "vision:setup-vision"
    url = reverse(name)
    return f"{url}?open={dimension.pk}" if dimension else url


@require_GET
def goal_list(request):
    """Goals are shown under their area of life, so the old list address leads there."""
    return redirect(_vision_url(get_default_user()))


@require_POST
def goal_add(request, dimension_pk):
    """Quick add under an area: a name only, which makes a state goal with nothing else (R7, R8)."""
    user = get_default_user()
    dimension = get_object_or_404(Dimension, pk=dimension_pk, user=user, archived_at__isnull=True)
    error = ""
    try:
        services.add_goal(dimension, request.POST.get("title", ""))
    except ValueError as exc:
        error = str(exc)
    return render(request, "vision/_area.html", {
        "dimension": dimension,
        "description": vision_services.current_description(dimension),
        "mode": "open",
        "goal_error": error,
    })


def _goal_context(goal, user, back=None, **extra):
    return {
        "goal": goal,
        "has_menu": user.has_completed_onboarding,
        "back_url": back or _vision_url(user, goal.dimension),
        "statuses": Goal.STATUS_CHOICES,
        "history": services.history(goal),
        "habits": goal.habits.filter(archived_at__isnull=True),
        **extra,
    }


@require_http_methods(["GET", "POST"])
def goal_detail(request, pk):
    """One goal: change what it says, how you will know and when, and see its status and history (R7 to R10)."""
    user = get_default_user()
    goal = _goal_or_404(user, pk)
    form = GoalForm(request.POST or None, instance=goal, user=user)
    back = back_url(request, _vision_url(user, goal.dimension))
    if request.method == "POST" and form.is_valid():
        goal = form.save()
        return redirect(back)
    return render(request, "goals/detail.html", _goal_context(
        goal, user, back=back, form=form, removing=request.GET.get("remove") == "1"))


@require_POST
def goal_remove(request, pk):
    user = get_default_user()
    goal = _goal_or_404(user, pk)
    services.archive_goal(goal)
    return redirect(back_url(request, _vision_url(user, goal.dimension)))


def _activity(request, goal, status=200, **extra):
    return render(request, "goals/_activity.html", _goal_context(goal, get_default_user(), **extra), status=status)


@require_POST
def goal_status(request, pk):
    """Change the status from the dropdown (R9)."""
    goal = _goal_or_404(get_default_user(), pk)
    try:
        services.set_status(goal, request.POST.get("status", ""))
    except ValueError:
        return HttpResponseBadRequest("Unknown status.")
    return _activity(request, goal)


@require_POST
def goal_update(request, pk):
    """Log an update (R10)."""
    goal = _goal_or_404(get_default_user(), pk)
    try:
        services.add_update(goal, request.POST.get("note"), request.POST.get("current_value"))
    except ValueError as error:
        return _activity(request, goal, update_error=str(error), note=request.POST.get("note", ""),
                         current_value=request.POST.get("current_value", ""))
    return _activity(request, goal)
