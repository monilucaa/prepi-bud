from django.http import HttpResponse, JsonResponse
from django.shortcuts import redirect, render
from django.templatetags.static import static
from django.views.decorators.cache import never_cache

from datetime import timedelta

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
    """Progress is a placeholder until version 2 (R32)."""
    return render(request, "core/placeholder.html", {
        "active": "progress", "title": "Progress",
        "text": "New ways to look back on your progress are coming. For now, your goals keep a history of every update.",
    })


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
