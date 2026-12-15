"""Tests of the repanier-demo-panel package.

They run inside the core test environment (the CI checks out the
repanier core, installs both packages and runs
``manage.py test demo_panel``): the demo is pinned as the reference
of the extension contract, so its own rules are asserted here.
"""
from unittest import mock

from django.test import TestCase


class ContractTest(TestCase):
    """The AppConfig honors the extension contract - and stays
    discoverable."""

    def test_repanier_ready_is_callable(self):
        # The presence of a callable repanier_ready is how
        # repanier.extensions discovers an extension.
        from demo_panel.apps import DemoPanelConfig

        self.assertTrue(callable(getattr(DemoPanelConfig, "repanier_ready", None)))

    def test_every_panel_entry_is_a_real_callable(self):
        # Regression of v1.0.0: a dotted python-path STRING was shipped
        # in the dict; the core treats a string entry as a TEMPLATE
        # name, so the panel silently failed (TemplateDoesNotExist,
        # logged and skipped). A panel entry is a real callable or a
        # template name like "demo_panel/panel.html".
        from demo_panel.apps import DemoPanelConfig
        from demo_panel.panels import note_count_panel

        panels = DemoPanelConfig.repanier_panels
        self.assertIn("dashboard", panels)
        self.assertIn("accounting_exports", panels)
        for slot, entries in panels.items():
            for entry in entries:
                self.assertTrue(
                    callable(entry),
                    f"The slot {slot} ships a non-callable panel entry: "
                    "a dotted path string is silently treated as a "
                    "template name by the core",
                )
        self.assertIs(panels["dashboard"][0], note_count_panel)


class PanelContentTest(TestCase):
    """The panel renders its own template with the count of its own
    table - no database needed: the count is mocked."""

    def test_the_panel_renders_with_zero_row(self):
        from demo_panel.panels import note_count_panel

        with mock.patch("demo_panel.models.DemoNote.objects") as manager:
            manager.count.return_value = 0
            html = note_count_panel(None, {})
        # The wording follows the active language: only the structure
        # and the interpolated count are asserted.
        self.assertIn("demo-extension-panel", html)
        self.assertNotIn("{{ counter }}", html)

    def test_the_panel_renders_the_interpolated_count(self):
        from demo_panel.panels import note_count_panel

        with mock.patch("demo_panel.models.DemoNote.objects") as manager:
            manager.count.return_value = 3
            html = note_count_panel(None, {})
        self.assertIn("demo-extension-panel", html)
        self.assertIn("3", html)
        self.assertNotIn("{{ counter }}", html)
