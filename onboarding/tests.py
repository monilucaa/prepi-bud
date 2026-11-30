from django.test import TestCase
from django.urls import reverse

from core.services import get_default_user


class WelcomeTests(TestCase):
    def test_first_visit_goes_to_the_welcome(self):  # R1
        response = self.client.get("/")
        self.assertRedirects(response, reverse("onboarding:welcome", args=[1]))

    def test_three_welcome_screens(self):
        self.assertContains(self.client.get(reverse("onboarding:welcome", args=[1])), "Hi, I'm PrepiBud")
        self.assertContains(self.client.get(reverse("onboarding:welcome", args=[2])), "Getting to know you")
        self.assertContains(self.client.get(reverse("onboarding:welcome", args=[3])), "Everything in one place")
        self.assertEqual(self.client.get(reverse("onboarding:welcome", args=[4])).status_code, 404)

    def test_safety_statement_is_in_learn_more(self):  # R2
        response = self.client.get(reverse("onboarding:welcome", args=[3]))
        self.assertContains(response, "general lifestyle guidance, not medical advice")
        self.assertContains(response, "Learn more")
        self.assertNotContains(response, "<details class=\"learn-more-box\" open>")

    def test_learn_more_link_opens_the_section(self):
        response = self.client.get(reverse("onboarding:welcome", args=[3]), {"open": "1"})
        self.assertContains(response, "learn-more-box\" open")

    def test_learn_more_on_step_two_opens_in_place(self):
        response = self.client.get(reverse("onboarding:welcome", args=[2]))
        self.assertContains(response, "<details")
        self.assertContains(response, "PrepiBud starts with who you are")
        self.assertNotContains(response, "open=1")

    def test_no_video_slot(self):  # R1
        response = self.client.get(reverse("onboarding:welcome", args=[1]))
        self.assertNotContains(response, "Watch a video")

    def test_back_links_go_to_the_previous_screen(self):
        self.assertNotContains(self.client.get(reverse("onboarding:welcome", args=[1])), "Back")
        self.assertContains(self.client.get(reverse("onboarding:welcome", args=[2])), reverse("onboarding:welcome", args=[1]))
        self.assertContains(self.client.get(reverse("vision:identity")), reverse("onboarding:welcome", args=[3]))


class FinishSetupTests(TestCase):
    def test_finishing_records_completion_and_opens_today(self):  # R1
        self.assertFalse(get_default_user().has_completed_onboarding)
        response = self.client.post(reverse("onboarding:finish"))
        self.assertRedirects(response, reverse("core:today"), fetch_redirect_response=False)
        self.assertTrue(get_default_user().has_completed_onboarding)

    def test_welcome_is_not_shown_again_after_setup(self):  # R1
        self.client.post(reverse("onboarding:finish"))
        self.assertRedirects(self.client.get("/"), reverse("core:today"), fetch_redirect_response=False)
        self.assertRedirects(
            self.client.get(reverse("onboarding:welcome", args=[1])),
            reverse("core:today"),
            fetch_redirect_response=False,
        )

    def test_finishing_twice_keeps_the_first_time(self):
        self.client.post(reverse("onboarding:finish"))
        first = get_default_user().onboarding_completed_at
        self.client.post(reverse("onboarding:finish"))
        self.assertEqual(get_default_user().onboarding_completed_at, first)

    def test_finish_needs_a_post(self):
        self.assertEqual(self.client.get(reverse("onboarding:finish")).status_code, 405)
