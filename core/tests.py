import json

from django.test import TestCase
from django.urls import reverse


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
