"""Where "Back" leads: the page the user came from, not a fixed parent."""
from urllib.parse import urlparse


def _local(path):
    return path if path and path.startswith("/") and not path.startswith("//") else ""


def back_url(request, default):
    """An explicit ?back= or posted back wins, then the page that linked here, else the default."""
    for candidate in (request.POST.get("back"), request.GET.get("back")):
        if _local(candidate):
            return candidate
    referer = urlparse(request.META.get("HTTP_REFERER", ""))
    if referer.netloc and referer.netloc == request.get_host() and referer.path != request.path:
        path = referer.path + (f"?{referer.query}" if referer.query else "")
        if _local(path):
            return path
    return default
