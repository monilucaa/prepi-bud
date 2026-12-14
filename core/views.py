from django.http import HttpResponse, HttpResponseBadRequest, JsonResponse
from django.shortcuts import redirect, render
from django.templatetags.static import static
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST

from datetime import date, timedelta

from django.utils import timezone

from vision.services import current_identity

from .services import get_default_user


def home(request):
    """First visit goes to the welcome. After setup, the app opens on Today's plan (R1)."""
    if get_default_user().has_completed_onboarding:
        return redirect("core:today")
    return redirect("onboarding:welcome", step=1)


def today(request):
    """Today's plan: the identity, the day's habits, this week and closing the day (R21 to R26, R34)."""
    from habits import checkins
    from habits.views import parse_day

    user = get_default_user()
    day = parse_day(request.GET.get("day"))
    return render(request, "core/today.html", {
        "date_label": f"{day:%A}, {day.day} {day:%B}",
        "title": "Today's plan" if day == checkins.today() else f"{day:%A}'s plan",
        "identity": current_identity(user),
        "plan": checkins.plan(user, day),
    })


def progress(request):
    """Progress: consistency of the habits and the movement of the goals (R27, R35 to R44)."""
    from . import progress as service

    user = get_default_user()
    state = service.State.from_query(request.GET)
    partial = request.headers.get("HX-Request") and not request.headers.get("HX-History-Restore-Request")
    template = "core/_progress_body.html" if partial else "core/progress.html"
    return render(request, template, service.build(user, state))


@require_POST
def progress_dismiss_recap(request):
    """Close the weekly review for good (R43). The card is removed from the page."""
    from . import progress as service

    try:
        week = date.fromisoformat(request.POST.get("week", ""))
    except ValueError:
        return HttpResponseBadRequest("Unknown week.")
    service.dismiss_review(get_default_user(), week)
    return HttpResponse("")


def health(request):
    """Used to check that the app is running."""
    return JsonResponse({"status": "ok"})


def manifest(request):
    """Web app manifest, so the phone can install PrepiBud to the home screen."""
    data = {
        "name": "PrepiBud",
        "short_name": "PrepiBud",
        "description": "A friendly planner for your whole-life routine.",
        "start_url": "/",
        "scope": "/",
        "display": "standalone",
        "background_color": "#FFF0F7",
        "theme_color": "#FFC3E4",
        "icons": [
            {"src": static("brand/icon-192.png"), "sizes": "192x192", "type": "image/png"},
            {"src": static("brand/icon-512.png"), "sizes": "512x512", "type": "image/png"},
            {
                "src": static("brand/icon-512.png"),
                "sizes": "512x512",
                "type": "image/png",
                "purpose": "maskable",
            },
        ],
    }
    return JsonResponse(data, content_type="application/manifest+json")


@never_cache
def service_worker(request):
    """Served from the site root so it can control every page. It does no caching yet."""
    js = (
        "// PrepiBud service worker: needed for installability. No offline caching yet.\n"
        "self.addEventListener('install', () => self.skipWaiting());\n"
        "self.addEventListener('activate', (event) => event.waitUntil(self.clients.claim()));\n"
        "self.addEventListener('fetch', () => {});\n"
    )
    return HttpResponse(js, content_type="text/javascript")
