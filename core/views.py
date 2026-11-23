from django.http import HttpResponse, JsonResponse
from django.shortcuts import render
from django.templatetags.static import static
from django.views.decorators.cache import never_cache


def home(request):
    return render(request, "core/home.html")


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
