from datetime import date

from django.http import HttpResponse, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_GET, require_POST

from core.navigation import back_url
from core.services import get_default_user

from . import checkins, services
from .forms import HabitForm
from .models import Habit, HabitTemplate


def _habit_or_404(user, pk):
    return get_object_or_404(Habit, pk=pk, user=user, archived_at__isnull=True)


def _list_url(user):
    return reverse("habits:list") if user.has_completed_onboarding else reverse("habits:setup")


def _card_response(request, user, habit=None, template=None, mode="closed", form=None, status=200):
    """Return the one card that changed, for the list to swap in place."""
    item = services.card(template=template or habit.template, habit=habit, user=user, mode=mode, form=form)
    return render(request, "habits/_card.html", {"item": item}, status=status)


def _list(request, setup):
    user = get_default_user()
    return render(request, "habits/list.html", {
        "setup": setup, "has_menu": not setup, "items": services.cards(user, request.GET.get("open", "")),
        "back_url": reverse("vision:setup-vision"),
    })


@require_GET
def habit_list(request):
    """The habits list: predefined and your own, each opening in place (R14, R15, R33)."""
    return _list(request, setup=not get_default_user().has_completed_onboarding)


@require_GET
def habit_setup(request):
    """Setup step 3: the same list, with Continue and no menu (R32)."""
    return _list(request, setup=True)


@require_GET
def template_card(request, template_pk):
    """A predefined habit nobody adopted yet, closed or open."""
    user = get_default_user()
    template = get_object_or_404(HabitTemplate, pk=template_pk)
    return _card_response(request, user, template=template, mode="open" if request.GET.get("open") == "1" else "closed")


@require_GET
def habit_card(request, pk):
    """One habit, closed (title and frequency), open (edit in place) or asking before it is removed."""
    user = get_default_user()
    habit = _habit_or_404(user, pk)
    mode = "open" if request.GET.get("open") == "1" else "remove" if request.GET.get("remove") == "1" else "closed"
    return _card_response(request, user, habit=habit, mode=mode)


@require_POST
def habit_adopt(request, template_pk):
    user = get_default_user()
    template = get_object_or_404(HabitTemplate, pk=template_pk)
    habit = services.adopt(user, template, frequency=request.POST.get("frequency"))
    if request.headers.get("HX-Request"):
        return _card_response(request, user, habit=habit)
    return redirect(_list_url(user))


@require_POST
def habit_save(request, pk):
    """Save the open card (R15). Success closes it, errors keep it open."""
    user = get_default_user()
    habit = _habit_or_404(user, pk)
    form = HabitForm(request.POST, instance=habit, user=user)
    if form.is_valid():
        form.save()
        return _card_response(request, user, habit=habit)
    habit.refresh_from_db()
    return _card_response(request, user, habit=habit, mode="open", form=form)


@require_POST
def habit_status(request, pk):
    user = get_default_user()
    habit = _habit_or_404(user, pk)
    try:
        services.set_status(habit, request.POST.get("status", ""))
    except ValueError:
        return _card_response(request, user, habit=habit, mode="open", status=400)
    return _card_response(request, user, habit=habit, mode="open")


@require_POST
def habit_remove(request, pk):
    user = get_default_user()
    services.archive_habit(_habit_or_404(user, pk))
    if request.headers.get("HX-Request"):
        return HttpResponse("")
    return redirect(_list_url(user))


def habit_new(request):
    """Create your own habit (R14, R15)."""
    user = get_default_user()
    form = HabitForm(request.POST or None, user=user)
    back = back_url(request, _list_url(user))
    if request.method == "POST" and form.is_valid():
        services.create_habit(user, **form.cleaned_data)
        return redirect(back)
    return render(request, "habits/form.html", {
        "form": form, "title": "Create a habit", "has_menu": user.has_completed_onboarding, "back_url": back, "uid": "new"})


# ---- Today's plan: check-offs, gratitude notes and closing the day (R21 to R26, R34) ----

def parse_day(value):
    """The day asked for, or today. A future day is today (R21)."""
    try:
        return checkins.clamp_day(date.fromisoformat(value or ""))
    except ValueError:
        return checkins.today()


def _plan(request, user, day, status=200, error=""):
    return render(request, "core/_plan.html", {"plan": checkins.plan(user, day), "plan_error": error}, status=status)


def _habit_for_plan(user, pk):
    return get_object_or_404(Habit, pk=pk, user=user, archived_at__isnull=True, status=Habit.ACTIVE)


@require_POST
def plan_check(request, pk):
    """Tick or untick (one tap and a second), or + and - for a counted habit."""
    user = get_default_user()
    habit = _habit_for_plan(user, pk)
    day = parse_day(request.POST.get("day"))
    op = request.POST.get("op", "toggle")
    try:
        if op == "inc":
            checkins.adjust(habit, day, 1)
        elif op == "dec":
            checkins.adjust(habit, day, -1)
        elif op == "no":
            checkins.toggle_not_met(habit, day)
        else:
            checkins.toggle(habit, day)
    except ValueError as error:
        return _plan(request, user, day, status=400, error=str(error))
    return _plan(request, user, day)


@require_POST
def plan_entry_add(request, pk):
    user = get_default_user()
    habit = _habit_for_plan(user, pk)
    day = parse_day(request.POST.get("day"))
    try:
        checkins.add_entry(habit, day, request.POST.get("text"))
    except ValueError as error:
        return _plan(request, user, day, error=str(error))
    return _plan(request, user, day)


@require_POST
def plan_entry_update(request, pk):
    user = get_default_user()
    day = parse_day(request.POST.get("day"))
    try:
        checkins.update_entry(user, pk, request.POST.get("text"))
    except checkins.LogEntry.DoesNotExist:
        return HttpResponseBadRequest("Unknown entry.")
    except ValueError as error:
        return _plan(request, user, day, error=str(error))
    return _plan(request, user, day)


@require_POST
def plan_entry_remove(request, pk):
    user = get_default_user()
    day = parse_day(request.POST.get("day"))
    try:
        checkins.remove_entry(user, pk)
    except checkins.LogEntry.DoesNotExist:
        return HttpResponseBadRequest("Unknown entry.")
    return _plan(request, user, day)


@require_POST
def plan_close(request):
    user = get_default_user()
    day = parse_day(request.POST.get("day"))
    checkins.toggle_closure(user, day)
    return _plan(request, user, day)
