import json

from django.test import TestCase
from django.urls import reverse

from core.services import get_default_user


class HealthTests(TestCase):
    def test_health_reports_ok(self):
        response = self.client.get(reverse("core:health"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})


class HomeTests(TestCase):
    def test_pages_carry_the_install_links(self):
        response = self.client.get(reverse("onboarding:welcome", args=[1]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "PrepiBud")
        self.assertContains(response, 'rel="manifest"')
        self.assertContains(response, "apple-touch-icon")


class InstallableAppTests(TestCase):
    def test_manifest_makes_the_app_installable(self):
        response = self.client.get(reverse("core:manifest"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "application/manifest+json")
        data = json.loads(response.content)
        self.assertEqual(data["display"], "standalone")
        self.assertEqual(data["start_url"], "/")
        sizes = {icon["sizes"] for icon in data["icons"]}
        self.assertTrue({"192x192", "512x512"} <= sizes)

    def test_service_worker_is_served_from_the_root(self):
        response = self.client.get("/service-worker.js")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "text/javascript")


class MenuAndTodayTests(TestCase):
    def setUp(self):
        from core.services import complete_onboarding, get_default_user
        complete_onboarding(get_default_user())

    def test_today_shows_the_date_the_identity_and_the_week(self):  # R23, R24
        from vision import services as vision_services
        vision_services.save_identity(get_default_user(), "I am curious.")
        response = self.client.get(reverse("core:today"))
        self.assertContains(response, "Today")
        self.assertContains(response, "I am curious.")
        self.assertContains(response, 'aria-current="date"')
        self.assertContains(response, "Your week so far")

    def test_today_explains_that_there_are_no_habits_yet(self):
        self.assertContains(self.client.get(reverse("core:today")), "No habits for today yet")

    def test_the_menu_has_four_places_and_marks_the_current_one(self):  # R32
        for name, label in [("core:today", "Today"), ("vision:my-vision", "My vision"), ("core:habits", "Habits"), ("core:progress", "Progress")]:
            response = self.client.get(reverse(name))
            self.assertContains(response, 'aria-label="Main"')
            for url in [reverse("core:today"), reverse("vision:my-vision"), reverse("core:habits"), reverse("core:progress")]:
                self.assertContains(response, f'href="{url}"')
            self.assertContains(response, f'aria-current="page">')
            self.assertRegex(response.content.decode(), rf'aria-current="page">\s*<svg[^>]*>.*?</svg>{label}</a>')

    def test_goals_sit_under_my_vision_in_the_menu(self):  # R32
        from goals.services import create_goal
        from vision.services import active_dimensions, ensure_default_dimensions
        ensure_default_dimensions(get_default_user())
        goal = create_goal(dimension=active_dimensions(get_default_user()).first(), title="Walk more")
        self.assertRegex(self.client.get(reverse("goals:detail", args=[goal.pk])).content.decode(), r'aria-current="page">\s*<svg[^>]*>.*?</svg>My vision</a>')

    def test_no_menu_during_setup(self):  # R32
        from core.models import User
        User.objects.update(onboarding_completed_at=None)
        self.assertNotContains(self.client.get(reverse("vision:setup-vision")), 'aria-label="Main"')
