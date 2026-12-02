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
    """Today's plan. For now: the date, the identity and the week. Habits arrive in a later slice (R23, R24)."""
    user = get_default_user()
    today_ = timezone.localdate()
    monday = today_ - timedelta(days=today_.weekday())
    week = [
        {"label": (monday + timedelta(days=i)).strftime("%a"), "is_today": monday + timedelta(days=i) == today_}
        for i in range(7)
    ]
    return render(
        request,
        "core/today.html",
        {"date_label": f"{today_:%A}, {today_.day} {today_:%B}", "identity": current_identity(user), "week": week},
    )


def habits(request):
    """Placeholder until the habits screens are built (Job 3)."""
    return render(request, "core/placeholder.html", {
        "active": "habits", "title": "Habits",
        "text": "Your habits will live here: the daily and weekly things that move you towards your goals. They come in the next step of the build.",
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
