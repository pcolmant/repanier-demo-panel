from typing import ClassVar

from django.apps import AppConfig

from demo_panel.panels import note_count_panel


class DemoPanelConfig(AppConfig):
    """A reference Repanier extension.

    It declares itself to the core by convention: the presence of a
    callable ``repanier_ready`` makes repanier.extensions discover it,
    and the ``repanier_panels`` dict contributes a panel to the core UI
    slots. The core never imports this package. A panel entry is a
    REAL callable or a template name - a dotted python path string is
    not one of them (the core would treat it as a template name).
    """

    name = "demo_panel"
    verbose_name = "Repanier demo panel"

    repanier_panels: ClassVar[dict] = {
        "dashboard": [note_count_panel],
        "accounting_exports": [note_count_panel],
    }

    def repanier_ready(self):
        # Nothing to register: the panel is discovered through
        # repanier_panels. A real extension would connect its signal
        # receivers here. This runs on every management command too
        # (migrate, collectstatic...): it must be idempotent and must
        # not fail when the tables are not there yet.
        pass
