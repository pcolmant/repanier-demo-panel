from django.contrib import admin

from demo_panel.models import DemoNote


@admin.register(DemoNote)
class DemoNoteAdmin(admin.ModelAdmin):
    """The extension registers the admin of its own models - nothing
    else. It never touches a core ModelAdmin."""

    list_display = ("customer", "note", "created_at")
    search_fields = ("note", "customer__short_basket_name")
