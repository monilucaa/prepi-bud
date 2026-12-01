from django.http import HttpResponse, JsonResponse
from django.shortcuts import redirect, render
from django.templatetags.static import static
from django.views.decorators.cache import never_cache

from .services import get_default_user


def home(request):
    """First visit goes to the welcome. After setup, the app opens on Today's plan (R1)."""
    if get_default_user().has_completed_onboarding:
        return redirect("core:today")
    return redirect("onboarding:welcome", step=1)


def today(request):
    """Placeholder until Today's plan is built (a later slice)."""
    return render(request, "core/today_placeholder.html")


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
