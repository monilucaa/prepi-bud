from urllib.parse import quote

from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_GET, require_POST

from core.navigation import back_url
from core.services import get_default_user

from . import services
from .forms import HabitForm
from .models import Habit, HabitTemplate


def _habit_or_404(user, pk):
    return get_object_or_404(Habit, pk=pk, user=user, archived_at__isnull=True)


def _list_url(user):
    return reverse("habits:list") if user.has_completed_onboarding else reverse("habits:setup")


def _card_response(request, user, habit=None, template=None):
    """Return the one card that changed, for the list to swap in place."""
    return render(request, "habits/_card.html", {"item": services.card(template=template or habit.template, habit=habit, user=user)})


def _list(request, setup):
    user = get_default_user()
    return render(request, "habits/list.html", {
        "setup": setup, "has_menu": not setup, "items": services.cards(user),
        "back_url": reverse("vision:setup-vision"),
    })


@require_GET
def habit_list(request):
    """The habits list: predefined and your own, each with its goal, priority, frequency and status (R14, R33)."""
    return _list(request, setup=not get_default_user().has_completed_onboarding)


@require_GET
def habit_setup(request):
    """Setup step 3: the same list, with Continue and no menu (R32)."""
    return _list(request, setup=True)


@require_POST
def habit_adopt(request, template_pk):
    user = get_default_user()
    template = get_object_or_404(HabitTemplate, pk=template_pk)
    habit = services.adopt(user, template, frequency=request.POST.get("frequency"))
    if request.headers.get("HX-Request"):
        return _card_response(request, user, habit=habit)
    return redirect(_list_url(user))


@require_POST
def habit_frequency(request, pk):
    user = get_default_user()
    habit = _habit_or_404(user, pk)
    try:
        services.set_frequency(habit, request.POST.get("frequency", ""))
    except ValueError:
        return render(request, "habits/_card.html", {"item": services.card(habit.template, habit, user)}, status=400)
    return _card_response(request, user, habit=habit)


@require_POST
def habit_status(request, pk):
    user = get_default_user()
    habit = _habit_or_404(user, pk)
    try:
        services.set_status(habit, request.POST.get("status", ""))
    except ValueError:
        return render(request, "habits/_card.html", {"item": services.card(habit.template, habit, user)}, status=400)
    if request.headers.get("HX-Request"):
        return _card_response(request, user, habit=habit)
    back = request.POST.get("back", "")
    return redirect(reverse("habits:detail", args=[habit.pk]) + (f"?back={quote(back)}" if back else ""))


def habit_new(request):
    """Create your own habit (R14, R15)."""
    user = get_default_user()
    form = HabitForm(request.POST or None, user=user)
    back = back_url(request, _list_url(user))
    if request.method == "POST" and form.is_valid():
        services.create_habit(user, **{k: v for k, v in form.cleaned_data.items()})
        return redirect(back)
    return render(request, "habits/form.html", _form_context(user, form, back, title="Create a habit"))


def habit_detail(request, pk):
    """Open a habit to edit it, change its status or remove it (R15, R33)."""
    user = get_default_user()
    habit = _habit_or_404(user, pk)
    form = HabitForm(request.POST or None, instance=habit, user=user)
    back = back_url(request, _list_url(user))
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect(back)
    context = _form_context(user, form, back, title=habit.name)
    context.update({
        "habit": habit, "history": services.history(habit), "removing": request.GET.get("remove") == "1",
        "evidence": list(habit.template.evidence.all()) if habit.template_id else [],
        "statuses": Habit.STATUS_CHOICES,
    })
    return render(request, "habits/detail.html", context)


@require_POST
def habit_remove(request, pk):
    user = get_default_user()
    services.archive_habit(_habit_or_404(user, pk))
    return redirect(back_url(request, _list_url(user)))


def _form_context(user, form, back, title):
    return {"form": form, "title": title, "has_menu": user.has_completed_onboarding, "back_url": back}
