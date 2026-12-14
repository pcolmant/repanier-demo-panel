from django.db import models
from django.utils.translation import gettext_lazy as _


class DemoNote(models.Model):
    """The extension-owned table of the demo.

    It demonstrates the migration rules: its table lives in the same
    database as the core (prefixed with the app label) and its foreign
    key points core-ward only, referenced by string - the core stays
    unaware of the extension.
    """

    customer = models.ForeignKey(
        "repanier.Customer",
        verbose_name=_("Member"),
        on_delete=models.CASCADE,
        related_name="demo_notes",
    )
    note = models.TextField(
        verbose_name=_("Note"), default="", blank=True
    )
    created_at = models.DateTimeField(
        verbose_name=_("Created at"), auto_now_add=True
    )

    def __str__(self):
        return self.note[:50]

    class Meta:
        verbose_name = _("Demo note")
        verbose_name_plural = _("Demo notes")
