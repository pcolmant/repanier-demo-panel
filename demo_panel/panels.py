from django.template.loader import render_to_string


def note_count_card(request, context):
    """A callable card renderer: reads the extension's own table and
    renders its template. A card that raises is logged and skipped by
    the core, it never breaks the screen - but a well-behaved one does
    not rely on that."""

    # Imported lazily: apps.py references this callable at class
    # definition time, and a module-level model import there would run
    # while the app registry is still populating.
    from demo_panel.models import DemoNote

    note_count = DemoNote.objects.count()
    return render_to_string(
        "demo_panel/panel.html", {"note_count": note_count}, request
    )


def last_note_card(request, context):
    """A second card renderer: shows the most recent row of the
    extension's own table."""

    # Imported lazily, same reason as note_count_card.
    from demo_panel.models import DemoNote

    last_note = DemoNote.objects.order_by("-created_at").first()
    return render_to_string(
        "demo_panel/panel_last.html",
        {"last_note": last_note.note if last_note else ""},
        request,
    )
