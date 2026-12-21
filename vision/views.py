from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from core.services import get_default_user

from goals import services as goals_services

from . import services
from .models import Dimension

EXAMPLE_IDENTITY = (
    "I am a kind-hearted, adventurous person who looks after my dear ones and finds joy in being "
    "active, in various ways. I want to keep improving in the things that already bring me so much "
    "joy, while doing good in this world."
)


def _cards(user, opened):
    """Every active area with its description. The area with this id (from ?open=) starts open."""
    goals_services.ensure_sample_goals(user)
    return [
        {"dimension": d, "description": services.current_description(d), "versions": services.earlier_descriptions(d),
         "mode": "open" if str(d.pk) == opened else "closed"}
        for d in services.active_dimensions(user)
    ]


def _card(request, dimension, mode="closed", error=None, status=200):
    """Render one area of life in one of its states: closed, open, rename or remove."""
    return render(
        request,
        "vision/_area.html",
        {
            "dimension": dimension,
            "description": services.current_description(dimension),
            "versions": services.earlier_descriptions(dimension) if mode == "open" else [],
            "mode": mode,
            "error": error,
        },
        status=status,
    )


def _dimension_or_404(user, pk):
    return get_object_or_404(Dimension, pk=pk, user=user, archived_at__isnull=True)


@require_http_methods(["GET", "POST"])
def identity(request):
    """Setup step 2: write who you are (R3)."""
    user = get_default_user()
    if request.method == "POST":
        services.save_identity(user, request.POST.get("statement", ""))
        return redirect("vision:setup-vision")
    return render(
        request,
        "vision/identity.html",
        {"statement": services.current_identity(user), "example": EXAMPLE_IDENTITY},
    )


@require_GET
def setup_vision(request):
    """Setup step 3: describe your best life in each area and add goals under it (R4, R5, R7)."""
    user = get_default_user()
    services.ensure_default_dimensions(user)
    return render(request, "vision/setup_vision.html", {"cards": _cards(user, request.GET.get("open", ""))})


@require_GET
def area(request, pk):
    """Show an area closed, or open for writing (?open=1)."""
    dimension = _dimension_or_404(get_default_user(), pk)
    return _card(request, dimension, "open" if request.GET.get("open") == "1" else "closed")


@require_POST
def area_save(request, pk):
    """Save the description, then close the area (R5, R6)."""
    dimension = _dimension_or_404(get_default_user(), pk)
    services.save_description(dimension, request.POST.get("description", ""))
    return _card(request, dimension, "closed")


@require_http_methods(["GET", "POST"])
def area_rename(request, pk):
    dimension = _dimension_or_404(get_default_user(), pk)
    if request.method == "POST":
        try:
            services.rename_dimension(dimension, request.POST.get("name", ""))
        except ValueError as exc:
            return _card(request, dimension, "rename", error=str(exc))
        return _card(request, dimension, "open")
    return _card(request, dimension, "rename")


@require_http_methods(["GET", "POST"])
def area_remove(request, pk):
    dimension = _dimension_or_404(get_default_user(), pk)
    if request.method == "POST":
        services.archive_dimension(dimension)
        return HttpResponse("")  # the card is replaced by nothing
    return _card(request, dimension, "remove")


@require_http_methods(["GET", "POST"])
def area_new(request):
    """The single + button at the end of the list: shows a name field, then adds the area."""
    user = get_default_user()
    if request.method == "POST":
        try:
            dimension = services.add_dimension(user, request.POST.get("name", ""))
        except ValueError as exc:
            response = render(request, "vision/_add.html", {"adding": True, "error": str(exc)})
            response["HX-Retarget"] = "#add-area"
            response["HX-Reswap"] = "outerHTML"
            return response
        # New card goes to the end of the list; the + button is put back out of band.
        card = _card(request, dimension, "open").content.decode()
        button = render(request, "vision/_add.html", {"adding": False, "oob": True}).content.decode()
        return HttpResponse(card + button)
    return render(request, "vision/_add.html", {"adding": request.GET.get("cancel") != "1"})


@require_GET
def my_vision(request):
    """My vision: the identity and every area of life with its description and goals (R32)."""
    user = get_default_user()
    services.ensure_default_dimensions(user)
    return render(request, "vision/my_vision.html", {
        "cards": _cards(user, request.GET.get("open", "")),
        "statement": services.current_identity(user),
        "versions": services.earlier_identities(user),
    })


@require_http_methods(["GET", "POST"])
def identity_card(request):
    """The identity statement on My vision: shown, or opened for editing in place (R3, R6)."""
    user = get_default_user()
    if request.method == "POST":
        services.save_identity(user, request.POST.get("statement", ""))
        editing = False
    else:
        editing = request.GET.get("edit") == "1"
    return render(request, "vision/_identity_card.html", {"statement": services.current_identity(user), "editing": editing,
                                                               "versions": services.earlier_identities(user)})
