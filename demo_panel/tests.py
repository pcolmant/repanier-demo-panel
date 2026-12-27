"""Tests of the repanier-demo-panel package.

They run inside the core test environment (the CI checks out the
repanier core, installs both packages and runs
``manage.py test demo_panel``): the demo is pinned as the reference
of the extension contract, so its own rules are asserted here.
"""

from unittest import mock

from django.apps import apps
from django.contrib.auth.models import User
from django.test import TestCase, override_settings
from django.urls import reverse


class ContractTest(TestCase):
    """The AppConfig honors the extension contract - and stays
    discoverable."""

    def test_repanier_ready_is_callable(self):
        # The presence of a callable repanier_ready is how
        # repanier.extensions discovers an extension.
        from demo_panel.apps import DemoPanelConfig

        self.assertTrue(callable(getattr(DemoPanelConfig, "repanier_ready", None)))

    def test_every_card_entry_is_a_valid_core_card(self):
        # The repanier_cards contract: every entry is a Card whose
        # kind / category / screen belong to the closed taxonomy of the
        # core, and the reports screen only accepts memo cards.
        from repanier import extensions

        from demo_panel.apps import DemoPanelConfig

        cards = DemoPanelConfig.repanier_cards
        self.assertTrue(cards)
        for card in cards:
            self.assertIsInstance(card, extensions.Card)
            self.assertIn(card.kind, extensions.CARD_KINDS)
            self.assertIn(card.category, extensions.CARD_CATEGORIES)
            self.assertIn(card.screen, extensions.CARD_SCREENS)
            if card.screen == extensions.SCREEN_REPORTS:
                self.assertEqual(card.kind, extensions.CARD_KIND_MEMO)
            self.assertTrue(
                callable(card.renderer) or isinstance(card.renderer, str),
                f"The card {card.id} renderer is neither a callable nor "
                "a template name",
            )

    def test_the_core_collects_the_demo_cards_on_both_screens(self):
        # extensions.cards() is the core-side reader: the demo card
        # lands in its category on the dashboard, and on the reports
        # screen.
        from repanier import extensions

        config = apps.get_app_config("demo_panel")
        with mock.patch("django.apps.apps.get_app_configs", return_value=[config]):
            group_cards = extensions.cards("dashboard", "group")
            members_cards = extensions.cards("dashboard", "members")
            reports_analysis = extensions.cards("reports", "analysis")
            reports_catalog = extensions.cards("reports", "catalog")
        self.assertEqual(
            [card.id for card in group_cards], ["demo-last-note-group", "demo-note-count"]
        )
        self.assertEqual([card.id for card in members_cards], ["demo-last-note"])
        self.assertEqual(
            [card.id for card in reports_analysis],
            ["demo-last-note-analysis", "demo-note-count-reports"],
        )
        self.assertEqual(
            [card.id for card in reports_catalog], ["demo-last-note-reports"]
        )


class CardContentTest(TestCase):
    """The card renders its own template with the count of its own
    table - no database needed: the count is mocked."""

    def test_the_card_renders_with_zero_row(self):
        from demo_panel.panels import note_count_card

        with mock.patch("demo_panel.models.DemoNote.objects") as manager:
            manager.all.return_value.count.return_value = 0
            html = note_count_card(None, {})
        # The wording follows the active language: only the structure
        # and the interpolated count are asserted.
        self.assertIn("demo-extension-panel", html)
        self.assertNotIn("{{ counter }}", html)

    def test_the_card_renders_the_interpolated_count(self):
        from demo_panel.panels import note_count_card

        with mock.patch("demo_panel.models.DemoNote.objects") as manager:
            manager.all.return_value.count.return_value = 3
            html = note_count_card(None, {})
        self.assertIn("demo-extension-panel", html)
        self.assertIn("3", html)
        self.assertNotIn("{{ counter }}", html)

    def test_the_last_note_card_renders_the_latest_row(self):
        from types import SimpleNamespace

        from demo_panel.panels import last_note_card

        with mock.patch("demo_panel.models.DemoNote.objects") as manager:
            manager.all.return_value.order_by.return_value.first.return_value = SimpleNamespace(
                note="Hello demo"
            )
            html = last_note_card(None, {})
        self.assertIn("demo-last-note", html)
        self.assertIn("Hello demo", html)

    def test_the_last_note_card_renders_empty_state(self):
        from demo_panel.panels import last_note_card

        with mock.patch("demo_panel.models.DemoNote.objects") as manager:
            manager.all.return_value.order_by.return_value.first.return_value = None
            html = last_note_card(None, {})
        self.assertIn("demo-last-note", html)


@override_settings(
    SECURE_SSL_REDIRECT=False, SESSION_COOKIE_SECURE=False, CSRF_COOKIE_SECURE=False
)
class ScreenRenderTest(TestCase):
    """End-to-end: both dashboard cards of the demo are actually
    served inside their matching core sections."""

    @classmethod
    def setUpTestData(cls):
        from repanier.tests.test_exports_access import create_staff_member

        cls.staff = create_staff_member(
            "demo-screen@example.com", "demo-screen@example.com"
        )

    def test_both_dashboard_cards_are_served(self):
        self.client.force_login(self.staff)
        response = self.client.get(reverse("repanier:dashboard"))
        self.assertEqual(response.status_code, 200)
        html = response.content.decode()
        self.assertIn('data-card-category="group"', html)
        self.assertIn('data-card-category="members"', html)
        self.assertIn("demo-extension-panel", html)
        self.assertIn("demo-last-note", html)

    def test_both_reports_cards_are_served(self):
        self.client.force_login(self.staff)
        response = self.client.get(reverse("repanier:accounting_exports"))
        self.assertEqual(response.status_code, 200)
        html = response.content.decode()
        self.assertIn('data-card-screen="reports"', html)
        self.assertIn('data-card-category="analysis"', html)
        self.assertIn('data-card-category="catalog"', html)
        self.assertIn("demo-extension-panel", html)
        self.assertIn("demo-last-note", html)


@override_settings(
    SECURE_SSL_REDIRECT=False, SESSION_COOKIE_SECURE=False, CSRF_COOKIE_SECURE=False
)
class CardPermissionTest(TestCase):
    """The demo cards declare a permission hook: an ordinary
    member never sees them, the coordination sees them, and the
    renderers scope their own queries (a non-superuser staff sees
    only his own customer's notes, the superuser sees all)."""

    @classmethod
    def setUpTestData(cls):
        from repanier.models.configuration import Configuration
        from repanier.models.customer import Customer
        from repanier.tests.test_exports_access import create_staff_member

        from demo_panel.models import DemoNote

        Configuration.objects.create(
            group_name="Test Group", name="100",
            bank_account="BE99 9999 9999 9999", currency="100",
        )
        cls.order_manager = create_staff_member(
            "demo-order@example.com", "demo-order@example.com",
            is_repanier_admin=False, is_order_manager=True,
        )
        cls.member = User.objects.create_user(
            username="demo-member@example.com",
            email="demo-member@example.com", password="x"
        )
        cls.member_customer = Customer.objects.create(
            user=cls.member, short_basket_name="DemoMembre", may_order=True
        )
        other_customer = Customer.objects.create(
            user=User.objects.create_user(
                username="demo-other@example.com", email="demo-other@example.com", password="x"
            ),
            short_basket_name="DemoAutre", may_order=True,
        )
        DemoNote.objects.create(customer=cls.member_customer, note="note du membre demo")
        DemoNote.objects.create(customer=other_customer, note="note d un autre membre")
        cls.superuser = User.objects.create_superuser(
            username="demo-admin@example.com", email="demo-admin@example.com", password="x"
        )

    def _dashboard_html(self, user):
        self.client.force_login(user)
        response = self.client.get(reverse("repanier:dashboard"))
        return response, response.content.decode()

    def test_an_ordinary_member_never_sees_the_cards(self):
        response, html = self._dashboard_html(self.member)
        self.assertEqual(response.status_code, 404)  # staff-only screen
        # Above all, the demo cards and the notes of the other members never leak.
        self.assertNotIn("demo-extension-panel", html)
        self.assertNotIn("note d un autre membre", html)

    def test_the_order_manager_sees_the_cards_scoped_to_his_own_notes(self):
        response, html = self._dashboard_html(self.order_manager)
        self.assertEqual(response.status_code, 200)
        self.assertIn("demo-extension-panel", html)
        # He has no customer of his own here: no note of anybody.
        self.assertNotIn("note d un autre membre", html)

    def test_the_superuser_sees_all_the_notes(self):
        response, html = self._dashboard_html(self.superuser)
        self.assertEqual(response.status_code, 200)
        self.assertIn("demo-extension-panel", html)
        self.assertIn("note d un autre membre", html)

    def test_the_permission_hook_itself(self):
        from types import SimpleNamespace

        from demo_panel.panels import may_view_demo_notes

        self.assertTrue(may_view_demo_notes(SimpleNamespace(user=self.superuser)))
        staff_request = SimpleNamespace(user=self.order_manager)
        # is_repanier_staff is set on the user object at sign in
        self.order_manager.is_repanier_staff = True
        self.assertTrue(may_view_demo_notes(staff_request))
        self.assertFalse(may_view_demo_notes(SimpleNamespace(user=self.member)))
        self.assertFalse(may_view_demo_notes(SimpleNamespace(user=None)))
