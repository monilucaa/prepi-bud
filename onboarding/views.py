from django.http import Http404
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.http import require_GET, require_POST

from core.services import complete_onboarding, get_default_user

STEPS = {1: "onboarding/welcome_1.html", 2: "onboarding/welcome_2.html", 3: "onboarding/welcome_3.html"}


@require_GET
def welcome(request, step):
    """The three welcome screens. They are not shown again once setup is done (R1)."""
    if get_default_user().has_completed_onboarding:
        return redirect("core:today")
    if step not in STEPS:
        raise Http404
    return render(
        request,
        STEPS[step],
        {
            "step": step,
            "back_url": reverse("onboarding:welcome", kwargs={"step": step - 1}) if step > 1 else "",
            "dots": [n == step for n in STEPS],
            "learn_more_open": request.GET.get("open") == "1",
        },
    )


@require_POST
def finish(request):
    """The user finished setting up: record it, and the app opens on Today's plan (R1)."""
    complete_onboarding(get_default_user())
    return redirect("core:today")
