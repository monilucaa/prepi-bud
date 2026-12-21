from django.test import TestCase
from django.urls import reverse

from core.services import get_default_user

from . import services
from .models import Dimension


class IdentityServiceTests(TestCase):
    def setUp(self):
        self.user = get_default_user()

    def test_empty_until_written(self):
        self.assertEqual(services.current_identity(self.user), "")

    def test_every_change_saves_a_new_dated_version(self):  # R6
        services.save_identity(self.user, "I am kind.")
        services.save_identity(self.user, "I am kind and curious.")
        self.assertEqual(services.current_identity(self.user), "I am kind and curious.")
        self.assertEqual(self.user.identity_versions.count(), 2)

    def test_unchanged_or_blank_text_saves_nothing(self):
        services.save_identity(self.user, "I am kind.")
        self.assertIsNone(services.save_identity(self.user, "  I am kind.  "))
        self.assertIsNone(services.save_identity(self.user, "   "))
        self.assertEqual(self.user.identity_versions.count(), 1)


class DimensionServiceTests(TestCase):
    def setUp(self):
        self.user = get_default_user()
        services.ensure_default_dimensions(self.user)

    def test_seven_suggested_areas_in_order(self):  # R4
        names = [d.name for d in services.active_dimensions(self.user)]
        self.assertEqual(names, services.DEFAULT_DIMENSIONS)
        self.assertEqual(len(names), 7)

    def test_suggestions_are_added_only_once(self):
        services.ensure_default_dimensions(self.user)
        self.assertEqual(self.user.dimensions.count(), 7)

    def test_removed_areas_are_not_suggested_again(self):
        services.archive_dimension(self.user.dimensions.first())
        services.ensure_default_dimensions(self.user)
        self.assertEqual(services.active_dimensions(self.user).count(), 6)

    def test_rename(self):
        dimension = self.user.dimensions.first()
        services.rename_dimension(dimension, "  Body and energy ")
        dimension.refresh_from_db()
        self.assertEqual(dimension.name, "Body and energy")

    def test_blank_names_are_refused(self):
        with self.assertRaises(ValueError):
            services.add_dimension(self.user, "   ")
        with self.assertRaises(ValueError):
            services.rename_dimension(self.user.dimensions.first(), "")

    def test_removing_archives_and_keeps_history(self):  # R29
        dimension = self.user.dimensions.first()
        services.save_description(dimension, "Strong and rested.")
        services.archive_dimension(dimension)
        dimension.refresh_from_db()
        self.assertIsNotNone(dimension.archived_at)
        self.assertNotIn(dimension, services.active_dimensions(self.user))
        self.assertEqual(dimension.versions.count(), 1)

    def test_added_area_goes_last(self):
        added = services.add_dimension(self.user, "Spirituality")
        self.assertEqual(list(services.active_dimensions(self.user))[-1], added)

    def test_description_is_optional_and_versioned(self):  # R5, R6
        dimension = self.user.dimensions.first()
        self.assertEqual(services.current_description(dimension), "")
        services.save_description(dimension, "Strong.")
        services.save_description(dimension, "Strong and rested.")
        self.assertEqual(services.current_description(dimension), "Strong and rested.")
        self.assertEqual(dimension.versions.count(), 2)
        self.assertIsNone(services.save_description(dimension, "Strong and rested."))


class SetupPagesTests(TestCase):
    def test_identity_page_saves_and_continues_to_the_vision(self):  # R3
        response = self.client.post(reverse("vision:identity"), {"statement": "I am curious."})
        self.assertRedirects(response, reverse("vision:setup-vision"))
        self.assertContains(self.client.get(reverse("vision:identity")), "I am curious.")

    def test_identity_can_be_skipped_for_now(self):
        response = self.client.post(reverse("vision:identity"), {"statement": ""})
        self.assertRedirects(response, reverse("vision:setup-vision"))

    def test_vision_page_lists_the_seven_areas_closed(self):  # R4
        response = self.client.get(reverse("vision:setup-vision"))
        for name in services.DEFAULT_DIMENSIONS:
            self.assertContains(response, name)
        self.assertNotContains(response, "<textarea")

    def test_vision_step_can_be_skipped(self):
        response = self.client.get(reverse("vision:setup-vision"))
        self.assertContains(response, "Skip for now")
        self.assertContains(response, "even if rough")
        # Skipping goes the same way as Continue: to the habits step, nothing is written.
        self.assertContains(response, f'class="btn-text skip" href="{reverse("habits:setup")}"')
        self.assertEqual(services.current_description(self.user_area()), "")

    def user_area(self):
        return get_default_user().dimensions.first()


class AreaInteractionTests(TestCase):
    def setUp(self):
        self.user = get_default_user()
        services.ensure_default_dimensions(self.user)
        self.dimension = self.user.dimensions.first()

    def test_open_shows_the_description_field(self):
        response = self.client.get(reverse("vision:area", args=[self.dimension.pk]), {"open": "1"})
        self.assertContains(response, "<textarea")
        self.assertContains(response, "Save")

    def test_save_stores_the_description_and_closes_with_a_check(self):  # R5
        url = reverse("vision:area-save", args=[self.dimension.pk])
        response = self.client.post(url, {"description": "Strong and rested."})
        self.assertEqual(services.current_description(self.dimension), "Strong and rested.")
        self.assertNotContains(response, "<textarea")
        self.assertContains(response, 'aria-label="Saved"')

    def test_cancel_drops_unsaved_text(self):
        services.save_description(self.dimension, "Saved text")
        response = self.client.get(reverse("vision:area", args=[self.dimension.pk]))
        self.assertNotContains(response, "<textarea")
        self.assertEqual(services.current_description(self.dimension), "Saved text")

    def test_rename(self):  # R4
        url = reverse("vision:area-rename", args=[self.dimension.pk])
        self.assertContains(self.client.get(url), 'name="name"')
        self.client.post(url, {"name": "Body and energy"})
        self.dimension.refresh_from_db()
        self.assertEqual(self.dimension.name, "Body and energy")

    def test_rename_to_blank_shows_a_message_and_keeps_the_name(self):
        old = self.dimension.name
        response = self.client.post(reverse("vision:area-rename", args=[self.dimension.pk]), {"name": " "})
        self.assertContains(response, "Please give the area a name.")
        self.dimension.refresh_from_db()
        self.assertEqual(self.dimension.name, old)

    def test_remove_asks_first_and_then_archives(self):  # R4, R29
        url = reverse("vision:area-remove", args=[self.dimension.pk])
        self.assertContains(self.client.get(url), "Anything you wrote for it will be lost")
        self.dimension.refresh_from_db()
        self.assertIsNone(self.dimension.archived_at)
        response = self.client.post(url)
        self.assertEqual(response.content, b"")
        self.dimension.refresh_from_db()
        self.assertIsNotNone(self.dimension.archived_at)
        self.assertEqual(Dimension.objects.count(), 7)

    def test_add_an_area(self):  # R4
        url = reverse("vision:area-new")
        self.assertContains(self.client.get(url), "Name of the new area")
        response = self.client.post(url, {"name": "Spirituality"})
        self.assertContains(response, "Spirituality")
        self.assertContains(response, 'hx-swap-oob="true"')  # the + button is put back
        self.assertEqual(services.active_dimensions(self.user).count(), 8)

    def test_add_with_blank_name_shows_a_message(self):
        response = self.client.post(reverse("vision:area-new"), {"name": ""})
        self.assertContains(response, "Please give the area a name.")
        self.assertEqual(response["HX-Retarget"], "#add-area")
        self.assertEqual(services.active_dimensions(self.user).count(), 7)

    def test_cancel_add_shows_the_plus_again(self):
        response = self.client.get(reverse("vision:area-new"), {"cancel": "1"})
        self.assertContains(response, 'aria-label="Add an area of life"')
        self.assertNotContains(response, "<input")

    def test_removed_area_cannot_be_opened(self):
        services.archive_dimension(self.dimension)
        response = self.client.get(reverse("vision:area", args=[self.dimension.pk]))
        self.assertEqual(response.status_code, 404)


class MyVisionTests(TestCase):
    def setUp(self):
        from core.services import complete_onboarding
        self.user = get_default_user()
        services.ensure_default_dimensions(self.user)
        complete_onboarding(self.user)

    def test_shows_identity_and_all_areas_closed(self):  # R32
        services.save_identity(self.user, "I am curious.")
        response = self.client.get(reverse("vision:my-vision"))
        self.assertContains(response, "I am curious.")
        for name in services.DEFAULT_DIMENSIONS:
            self.assertContains(response, name)
        self.assertNotContains(response, "<textarea")

    def test_identity_can_be_edited_in_place(self):  # R3, R6
        hx = {"HTTP_HX_REQUEST": "true"}
        self.assertContains(self.client.get(reverse("vision:identity-card") + "?edit=1", **hx), "<textarea")
        response = self.client.post(reverse("vision:identity-card"), {"statement": "I am calm."}, **hx)
        self.assertContains(response, "I am calm.")
        self.assertNotContains(response, "<textarea")
        self.assertEqual(self.user.identity_versions.count(), 1)

    def test_cancelling_identity_edit_changes_nothing(self):
        services.save_identity(self.user, "Before")
        response = self.client.get(reverse("vision:identity-card"))
        self.assertContains(response, "Before")
        self.assertEqual(self.user.identity_versions.count(), 1)

    def test_open_area_lists_its_goals_with_status(self):  # R7
        from goals.services import create_goal
        area = services.active_dimensions(self.user).first()
        goal = create_goal(dimension=area, title="Walk more")
        response = self.client.get(reverse("vision:area", args=[area.pk]) + "?open=1")
        self.assertContains(response, "Walk more")
        self.assertContains(response, reverse("goals:detail", args=[goal.pk]))
        self.assertContains(response, 'name="title"')  # quick add under the area

    def test_removed_goals_are_not_listed(self):  # R7
        from goals.services import archive_goal, create_goal
        area = services.active_dimensions(self.user).first()
        archive_goal(create_goal(dimension=area, title="Gone goal"))
        self.assertNotContains(self.client.get(reverse("vision:area", args=[area.pk]) + "?open=1"), "Gone goal")


class EarlierVersionsTests(TestCase):  # R6
    def setUp(self):
        from core.services import complete_onboarding
        self.user = get_default_user()
        services.ensure_default_dimensions(self.user)
        complete_onboarding(self.user)
        self.area = services.active_dimensions(self.user).first()

    def test_the_current_text_is_not_listed_and_the_newest_earlier_one_comes_first(self):
        for text in ("One", "Two", "Three"):
            services.save_identity(self.user, text)
        self.assertEqual([v["text"] for v in services.earlier_identities(self.user)], ["Two", "One"])

    def test_blank_descriptions_are_left_out(self):
        for text in ("First", "", "Third"):
            services.save_description(self.area, text)
        self.assertEqual([v["text"] for v in services.earlier_descriptions(self.area)], ["First"])

    def test_no_earlier_version_says_so(self):
        services.save_identity(self.user, "Only one")
        self.assertContains(self.client.get(reverse("vision:my-vision")), "No earlier versions yet.")

    def test_my_vision_shows_earlier_identities_with_dates(self):
        services.save_identity(self.user, "I am curious.")
        services.save_identity(self.user, "I am calm.")
        response = self.client.get(reverse("vision:my-vision"))
        self.assertContains(response, "Earlier versions")
        self.assertContains(response, "I am curious.")
        self.assertContains(response, "version-date")

    def test_saving_in_place_adds_the_old_text(self):
        services.save_identity(self.user, "Before")
        response = self.client.post(reverse("vision:identity-card"), {"statement": "After"}, HTTP_HX_REQUEST="true")
        self.assertContains(response, "Before")

    def test_an_open_area_lists_its_earlier_descriptions_and_a_closed_one_does_not(self):
        services.save_description(self.area, "Old words")
        services.save_description(self.area, "New words")
        opened = self.client.get(reverse("vision:area", args=[self.area.pk]) + "?open=1", HTTP_HX_REQUEST="true")
        self.assertContains(opened, "Old words")
        closed = self.client.get(reverse("vision:area", args=[self.area.pk]), HTTP_HX_REQUEST="true")
        self.assertNotContains(closed, "Old words")

    def test_earlier_versions_change_nothing_else(self):
        services.save_description(self.area, "A")
        services.save_description(self.area, "B")
        self.assertEqual(services.current_description(self.area), "B")
