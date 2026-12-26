from typing import ClassVar

from django.apps import AppConfig
from repanier.extensions import Card

from demo_panel.panels import last_note_card, may_view_demo_notes, note_count_card


class DemoPanelConfig(AppConfig):
    """A reference Repanier extension.

    It declares itself to the core by convention: the presence of a
    callable ``repanier_ready`` makes repanier.extensions discover it,
    and the ``repanier_cards`` tuple contributes cards to the core
    screens. The core never imports this package. A card declares a
    screen (``dashboard`` / ``reports``), a business category of the
    closed taxonomy and a kind (``feature`` / ``memo``); it declares
    NO placement - the core owns it.
    """

    name = "demo_panel"
    verbose_name = "Repanier demo panel"

    repanier_cards: ClassVar[tuple] = (
        Card(
            id="demo-note-count",
            kind="memo",
            category="group",
            permission=may_view_demo_notes,
            renderer=note_count_card,
        ),
        Card(
            id="demo-last-note",
            kind="memo",
            category="members",
            permission=may_view_demo_notes,
            renderer=last_note_card,
        ),
        Card(
            id="demo-last-note-group",
            kind="memo",
            category="group",
            permission=may_view_demo_notes,
            renderer=last_note_card,
        ),
        Card(
            id="demo-note-count-reports",
            kind="memo",
            category="analysis",
            screen="reports",
            permission=may_view_demo_notes,
            renderer=note_count_card,
        ),
        Card(
            id="demo-last-note-reports",
            kind="memo",
            category="catalog",
            screen="reports",
            permission=may_view_demo_notes,
            renderer=last_note_card,
        ),
        Card(
            id="demo-last-note-analysis",
            kind="memo",
            category="analysis",
            screen="reports",
            permission=may_view_demo_notes,
            renderer=last_note_card,
        ),
    )

    def repanier_ready(self):
        # Nothing to register: the cards are discovered through
        # repanier_cards. A real extension would connect its signal
        # receivers here. This runs on every management command too
        # (migrate, collectstatic...): it must be idempotent and must
        # not fail when the tables are not there yet.
        pass
