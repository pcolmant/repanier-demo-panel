from django.template.loader import render_to_string


def may_view_demo_notes(request):
    """The permission hook declared on every demo card: only the
    coordination (staff) and the superuser see member notes - an
    ordinary member never sees the cards at all."""
    user = getattr(request, "user", None)
    if user is None or not user.is_authenticated:
        return False
    return bool(user.is_superuser or getattr(user, "is_repanier_staff", False))


def _visible_notes(request):
    """The notes the current request may show: the superuser sees
    all of them, any other allowed user only his own customer's.
    The renderer scopes its own query - the permission hook only
    decides whether the card exists."""
    from demo_panel.models import DemoNote

    qs = DemoNote.objects.all()
    user = getattr(request, "user", None)
    if user is not None and user.is_authenticated and not user.is_superuser:
        customer_id = getattr(user, "customer_id", None)
        qs = qs.filter(customer_id=customer_id) if customer_id else qs.none()
    return qs


def note_count_card(request, context):
    """A callable card renderer: reads the extension's own table and
    renders its template. A card that raises is logged and skipped by
    the core, it never breaks the screen - but a well-behaved one does
    not rely on that."""

    note_count = _visible_notes(request).count()
    return render_to_string(
        "demo_panel/panel.html", {"note_count": note_count}, request
    )


def last_note_card(request, context):
    """A second card renderer: shows the most recent row of the
    extension's own table."""

    last_note = _visible_notes(request).order_by("-created_at").first()
    return render_to_string(
        "demo_panel/panel_last.html",
        {"last_note": last_note.note if last_note else ""},
        request,
    )
