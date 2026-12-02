from django.http import HttpResponse, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from core.services import get_default_user

from . import services
from .forms import GoalForm
from .models import Goal


def _goal_or_404(user, pk):
    return get_object_or_404(Goal, pk=pk, dimension__user=user, archived_at__isnull=True)


def _card_context(goal, mode="closed", **extra):
    return {
        "goal": goal,
        "mode": mode,
        "statuses": Goal.STATUS_CHOICES,
        "history": services.history(goal) if mode == "open" else [],
        **extra,
    }


def _card(request, goal, mode="closed", status=200, **extra):
    """Render one goal as an expandable card: closed, open or asking to remove (R7)."""
    return render(request, "goals/_goal.html", _card_context(goal, mode, **extra), status=status)


@require_GET
def goal_list(request):
    """All goals grouped by area of life, each expandable. Also the third setup step (R7, R12)."""
    user = get_default_user()
    services.ensure_sample_goals(user)
    setting_up = not user.has_completed_onboarding
    opened = request.GET.get("open", "")
    groups = []
    for group in services.goals_by_area(user):
        cards = []
        for goal in group["goals"]:
            mode = "open" if str(goal.pk) == opened else "closed"
            cards.append({"goal": goal, "mode": mode, "history": services.history(goal) if mode == "open" else []})
        groups.append({"dimension": group["dimension"], "goals": cards})
    return render(
        request,
        "goals/list.html",
        {
            "groups": groups,
            "statuses": Goal.STATUS_CHOICES,
            "setting_up": setting_up,
            "back_url": reverse("vision:setup-vision") if setting_up else "",
        },
    )


@require_GET
def goal_detail(request, pk):
    """One goal's card, for the list to open or close it (?open=1) or ask before removing (?remove=1)."""
    goal = _goal_or_404(get_default_user(), pk)
    if request.headers.get("HX-Request") != "true":
        return redirect(f"{reverse('goals:list')}?open={goal.pk}")
    mode = "open" if request.GET.get("open") == "1" else "remove" if request.GET.get("remove") == "1" else "closed"
    return _card(request, goal, mode)


@require_http_methods(["GET", "POST"])
def goal_new(request):
    user = get_default_user()
    initial = {"kind": Goal.MEASURABLE}
    if request.GET.get("area"):
        initial["dimension"] = request.GET["area"]
    form = GoalForm(request.POST or None, user=user, initial=initial)
    if request.method == "POST" and form.is_valid():
        goal = form.save()
        return redirect(f"{reverse('goals:list')}?open={goal.pk}")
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
        return redirect(f"{reverse('goals:list')}?open={goal.pk}")
    return render(
        request,
        "goals/form.html",
        {"form": form, "title": "Edit goal", "back_url": f"{reverse('goals:list')}?open={goal.pk}", "submit": "Save", "editing": True},
    )


@require_POST
def goal_remove(request, pk):
    services.archive_goal(_goal_or_404(get_default_user(), pk))
    response = HttpResponse()
    response["HX-Redirect"] = reverse("goals:list")
    return response


@require_POST
def goal_status(request, pk):
    """Change the status from the dropdown (R9)."""
    goal = _goal_or_404(get_default_user(), pk)
    try:
        services.set_status(goal, request.POST.get("status", ""))
    except ValueError:
        return HttpResponseBadRequest("Unknown status.")
    return _card(request, goal, "open")


@require_POST
def goal_update(request, pk):
    """Log an update (R10)."""
    goal = _goal_or_404(get_default_user(), pk)
    try:
        services.add_update(goal, request.POST.get("note"), request.POST.get("current_value"))
    except ValueError as error:
        return _card(request, goal, "open", update_error=str(error), note=request.POST.get("note", ""),
                     current_value=request.POST.get("current_value", ""))
    return _card(request, goal, "open")
