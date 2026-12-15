from django.template.loader import render_to_string


def note_count_panel(request, context):
    """A callable panel: reads the extension's own table and renders
    its template. A panel that raises is logged and skipped by the core,
    it never breaks the screen - but a well-behaved one does not rely
    on that."""
    # Imported lazily: apps.py references this callable at class
    # definition time, and a module-level model import there would run
    # while the app registry is still populating.
    from demo_panel.models import DemoNote

    note_count = DemoNote.objects.count()
    return render_to_string(
        "demo_panel/panel.html", {"note_count": note_count}, request
    )
