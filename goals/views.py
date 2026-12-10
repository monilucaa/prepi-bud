from django.http import HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from core.services import get_default_user

from . import services
from .forms import GoalForm
from .models import Goal


def _goal_or_404(user, pk):
    return get_object_or_404(Goal, pk=pk, dimension__user=user, archived_at__isnull=True)


@require_GET
def goal_list(request):
    """All goals grouped by area of life. Also the third setup step (R7, R12)."""
    user = get_default_user()
    services.ensure_sample_goals(user)
    setting_up = not user.has_completed_onboarding
    return render(
        request,
        "goals/list.html",
        {
            "groups": services.goals_by_area(user),
            "setting_up": setting_up,
            "back_url": reverse("vision:setup-vision") if setting_up else reverse("core:today"),
        },
    )


def _detail(request, goal, removing=False, error="", note="", current_value="", status=200):
    return render(request, "goals/detail.html", {
        "goal": goal,
        "removing": removing,
        "statuses": Goal.STATUS_CHOICES,
        "history": services.history(goal),
        "update_error": error,
        "note": note,
        "current_value": current_value,
    }, status=status)


@require_GET
def goal_detail(request, pk):
    goal = _goal_or_404(get_default_user(), pk)
    return _detail(request, goal, removing=request.GET.get("remove") == "1")


@require_http_methods(["GET", "POST"])
def goal_new(request):
    user = get_default_user()
    initial = {"kind": Goal.MEASURABLE}
    if request.GET.get("area"):
        initial["dimension"] = request.GET["area"]
    form = GoalForm(request.POST or None, user=user, initial=initial)
    if request.method == "POST" and form.is_valid():
        goal = form.save()
        return redirect("goals:detail", pk=goal.pk)
    return render(
        request,
        "goals/form.html",
        {"form": form, "title": "Add a goal", "back_url": reverse("goals:list"), "submit": "Save goal", "editing": False},
    )


@require_http_methods(["GET", "POST"])
def goal_edit(request, pk):
    user = get_default_user()
    goal = _goal_or_404(user, pk)
    form = GoalForm(request.POST or None, instance=goal, user=user)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("goals:detail", pk=goal.pk)
    return render(
        request,
        "goals/form.html",
        {"form": form, "title": "Edit goal", "back_url": reverse("goals:detail", args=[goal.pk]), "submit": "Save", "editing": True},
    )


@require_POST
def goal_remove(request, pk):
    services.archive_goal(_goal_or_404(get_default_user(), pk))
    return redirect("goals:list")


@require_POST
def goal_status(request, pk):
    """Change the status from the dropdown (R9)."""
    goal = _goal_or_404(get_default_user(), pk)
    try:
        services.set_status(goal, request.POST.get("status", ""))
    except ValueError:
        return HttpResponseBadRequest("Unknown status.")
    return redirect("goals:detail", pk=goal.pk)


@require_POST
def goal_update(request, pk):
    """Log an update (R10)."""
    goal = _goal_or_404(get_default_user(), pk)
    try:
        services.add_update(goal, request.POST.get("note"), request.POST.get("current_value"))
    except ValueError as error:
        return _detail(request, goal, error=str(error), note=request.POST.get("note", ""),
                       current_value=request.POST.get("current_value", ""))
    return redirect("goals:detail", pk=goal.pk)
