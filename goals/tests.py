import importlib
from datetime import date

from django.test import TestCase
from django.urls import reverse

from core.services import complete_onboarding, get_default_user
from vision import services as vision_services

from . import services
from .models import Goal

HX = {"HTTP_HX_REQUEST": "true"}


class GoalTestCase(TestCase):
    def setUp(self):
        self.user = get_default_user()
        vision_services.ensure_default_dimensions(self.user)
        self.area = vision_services.active_dimensions(self.user).first()

    def make_goal(self, **kwargs):
        defaults = dict(dimension=self.area, title="Walk more", kind=Goal.STATE, description="Walk daily")
        defaults.update(kwargs)
        return services.create_goal(**defaults)

    def card(self, goal, query=""):
        return self.client.get(reverse("goals:detail", args=[goal.pk]) + query)


class SampleGoalTests(GoalTestCase):
    def test_three_sample_goals_appear_under_their_areas_on_first_visit(self):  # R7, R12
        self.client.get(reverse("vision:setup-vision"))
        self.assertEqual(Goal.objects.count(), 3)
        for area in vision_services.active_dimensions(self.user):
            response = self.client.get(reverse("vision:setup-vision") + f"?open={area.pk}")
            for goal in area.active_goals:
                self.assertContains(response, goal.title)

    def test_samples_describe_the_state_in_the_description(self):  # R12
        self.client.get(reverse("vision:setup-vision"))
        self.assertTrue(all(g.description for g in Goal.objects.all()))

    def test_samples_are_grouped_under_their_areas(self):  # R7, R12
        self.client.get(reverse("vision:setup-vision"))
        by_area = {}
        for g in Goal.objects.all().order_by("pk"):
            by_area.setdefault(g.dimension.name, []).append(g.title)
        self.assertEqual(by_area["Physical health and energy"], ["Keep or improve strength", "Nourishing your body"])
        self.assertEqual(by_area["Mental and emotional wellbeing"], ["Live happily and in line with your identity"])

    def test_samples_are_added_only_once(self):  # R12
        self.client.get(reverse("vision:setup-vision"))
        for goal in Goal.objects.all():
            services.archive_goal(goal)
        response = self.client.get(reverse("vision:setup-vision"))
        self.assertEqual(Goal.objects.count(), 3)
        self.assertNotContains(response, "Nourishing your body")

    def test_sample_for_a_removed_area_is_skipped(self):  # R4, R12
        vision_services.archive_dimension(vision_services.active_dimensions(self.user).get(name="Physical health and energy"))
        self.client.get(reverse("vision:setup-vision"))
        self.assertEqual(Goal.objects.count(), 1)

    def test_sample_goals_have_a_status_record(self):  # R9, R12
        self.client.get(reverse("vision:setup-vision"))
        self.assertEqual(Goal.objects.first().status_changes.count(), 1)

    def test_goals_are_listed_with_the_area_description_visible(self):  # R5, R7
        area = self.area
        vision_services.save_description(area, "Strong and calm")
        self.make_goal()
        response = self.client.get(reverse("vision:my-vision") + f"?open={area.pk}")
        self.assertContains(response, "Strong and calm")
        self.assertContains(response, "Walk more")
        self.assertContains(response, reverse("goals:detail", args=[Goal.objects.get(title="Walk more").pk]))


class AddUnderAreaTests(GoalTestCase):
    def add(self, title, area=None):
        return self.client.post(reverse("goals:add", args=[(area or self.area).pk]), {"title": title}, **HX)

    def test_a_name_alone_makes_a_state_goal(self):  # R7, R8
        response = self.add("  Run a 10k  ")
        goal = Goal.objects.get(title="Run a 10k")
        self.assertEqual((goal.kind, goal.description, goal.status, goal.target_date), (Goal.STATE, "", "new", None))
        self.assertContains(response, "Run a 10k")
        self.assertEqual(goal.status_changes.count(), 1)  # R9

    def test_the_area_stays_open_with_its_vision_visible(self):  # R7
        vision_services.save_description(self.area, "Strong and calm")
        response = self.add("Run a 10k")
        self.assertContains(response, "Strong and calm")
        self.assertContains(response, 'name="title"')

    def test_name_is_required(self):
        response = self.add("   ")
        self.assertContains(response, "Please give the goal a name.")
        self.assertEqual(Goal.objects.count(), 0)

    def test_cannot_add_to_a_removed_area(self):
        vision_services.archive_dimension(self.area)
        self.assertEqual(self.add("x").status_code, 404)

    def test_add_needs_a_post(self):
        self.assertEqual(self.client.get(reverse("goals:add", args=[self.area.pk])).status_code, 405)

    def test_old_list_address_leads_to_the_vision(self):
        self.assertRedirects(self.client.get(reverse("goals:list")), reverse("vision:setup-vision"), fetch_redirect_response=False)
        complete_onboarding(self.user)
        self.assertRedirects(self.client.get(reverse("goals:list")), reverse("vision:my-vision"), fetch_redirect_response=False)


class GoalScreenTests(GoalTestCase):
    def save(self, goal, **data):
        base = {"dimension": goal.dimension_id, "title": goal.title, "kind": "state"}
        base.update(data)
        return self.client.post(reverse("goals:detail", args=[goal.pk]), base)

    def test_screen_is_prefilled(self):  # R7
        goal = self.make_goal()
        response = self.card(goal)
        self.assertContains(response, "Goal")
        self.assertContains(response, 'value="Walk more"')
        self.assertContains(response, "Walk daily")
        self.assertContains(response, "Describe the state you want to reach")
        self.assertContains(response, "Leave it empty if this is something you want to keep doing")
        self.assertEqual(response.content.decode().count("<textarea"), 2)  # description + update note

    def test_save_returns_to_the_area_on_the_vision(self):  # R7
        goal = self.make_goal()
        response = self.save(goal, title="Walk a lot", description="Walk every day")
        self.assertRedirects(response, reverse("vision:setup-vision") + f"?open={self.area.pk}", fetch_redirect_response=False)
        goal.refresh_from_db()
        self.assertEqual((goal.title, goal.description), ("Walk a lot", "Walk every day"))

    def test_after_setup_save_returns_to_my_vision(self):  # R32
        complete_onboarding(self.user)
        goal = self.make_goal()
        self.assertRedirects(self.save(goal), reverse("vision:my-vision") + f"?open={self.area.pk}", fetch_redirect_response=False)
        self.assertContains(self.card(goal), 'aria-label="Main"')

    def test_no_menu_during_setup(self):  # R32
        self.assertNotContains(self.card(self.make_goal()), 'aria-label="Main"')

    def test_add_numbers(self):  # R8
        goal = self.make_goal()
        self.save(goal, kind="measurable", unit="km", start_value="5", target_value="10", target_date="2027-03-31")
        goal.refresh_from_db()
        self.assertEqual((goal.kind, goal.unit, goal.measure_summary, goal.when_summary), ("measurable", "km", "From 5 km to 10 km", "By 31 March 2027"))

    def test_number_goal_needs_a_unit(self):  # R8
        response = self.save(self.make_goal(), kind="measurable")
        self.assertContains(response, "Please say what you measure, for example kg.")

    def test_bad_number_is_explained(self):
        response = self.save(self.make_goal(), kind="measurable", unit="kg", target_value="abc")
        self.assertContains(response, "number")

    def test_start_target_and_date_are_optional(self):  # R8
        goal = self.make_goal()
        self.save(goal, kind="measurable", unit="kg")
        goal.refresh_from_db()
        self.assertIsNone(goal.target_value)
        self.assertEqual(goal.when_summary, "Ongoing")

    def test_switching_to_state_drops_number_fields_but_keeps_the_date(self):  # R8
        goal = self.make_goal(kind=Goal.MEASURABLE, unit="kg", start_value=5, target_value=3, target_date=date(2027, 1, 1))
        self.save(goal, kind="state", unit="kg", start_value="5", target_value="3", target_date="2027-01-01")
        goal.refresh_from_db()
        self.assertEqual((goal.unit, goal.start_value, goal.target_value, goal.target_date), ("", None, None, date(2027, 1, 1)))

    def test_can_clear_the_date_to_make_a_goal_ongoing(self):  # R8
        goal = self.make_goal(target_date=date(2026, 12, 31))
        self.save(goal, target_date="")
        goal.refresh_from_db()
        self.assertIsNone(goal.target_date)

    def test_can_move_a_goal_to_another_area(self):  # R7
        goal = self.make_goal()
        other = vision_services.active_dimensions(self.user)[1]
        self.save(goal, dimension=other.pk)
        goal.refresh_from_db()
        self.assertEqual(goal.dimension, other)

    def test_errors_keep_the_goal(self):
        goal = self.make_goal()
        response = self.save(goal, title="")
        self.assertContains(response, "Please give the goal a name.")
        goal.refresh_from_db()
        self.assertEqual(goal.title, "Walk more")

    def test_remove_asks_first(self):
        goal = self.make_goal()
        response = self.card(goal, "?remove=1")
        self.assertContains(response, "Remove this goal?")
        goal.refresh_from_db()
        self.assertIsNone(goal.archived_at)

    def test_remove_archives_not_deletes(self):  # R7, R29
        goal = self.make_goal()
        response = self.client.post(reverse("goals:remove", args=[goal.pk]))
        self.assertRedirects(response, reverse("vision:setup-vision") + f"?open={self.area.pk}", fetch_redirect_response=False)
        goal.refresh_from_db()
        self.assertIsNotNone(goal.archived_at)
        self.assertEqual(self.card(goal).status_code, 404)
        self.assertNotContains(self.client.get(reverse("vision:setup-vision")), "Walk more")

    def test_remove_needs_a_post(self):
        self.assertEqual(self.client.get(reverse("goals:remove", args=[self.make_goal().pk])).status_code, 405)

    def test_unknown_goal_is_404(self):
        self.assertEqual(self.card(type("G", (), {"pk": 999})()).status_code, 404)


class SummaryTests(GoalTestCase):
    def test_number_summaries(self):  # R8
        g = Goal(kind=Goal.MEASURABLE, unit="kg")
        self.assertEqual(g.measure_summary, "Measured in kg")
        g.target_value = 50
        self.assertEqual(g.measure_summary, "Reach 50 kg")
        g.start_value = 52.5
        self.assertEqual(g.measure_summary, "From 52.5 kg to 50 kg")

    def test_state_has_no_measure_and_no_date_is_ongoing(self):  # R8
        g = Goal(kind=Goal.STATE)
        self.assertEqual(g.measure_summary, "")
        self.assertEqual(g.when_summary, "Ongoing")
        g.target_date = date(2026, 12, 31)
        self.assertEqual(g.when_summary, "By 31 December 2026")


class StatusAndUpdateTests(GoalTestCase):
    def test_status_is_a_dropdown_with_the_current_one_selected(self):  # R9
        goal = self.make_goal()
        response = self.card(goal, "?open=1")
        self.assertContains(response, '<option value="new" selected>New</option>')
        for label in ["In progress", "Achieved", "Paused", "Dropped"]:
            self.assertContains(response, label)

    def test_changing_status_is_saved_and_dated(self):  # R9
        goal = self.make_goal()
        response = self.client.post(reverse("goals:status", args=[goal.pk]), {"status": "paused"}, **HX)
        goal.refresh_from_db()
        self.assertEqual(goal.status, "paused")
        self.assertEqual(goal.status_changes.count(), 2)
        self.assertContains(response, "Status set to Paused")

    def test_same_status_adds_no_history(self):  # R9
        goal = self.make_goal()
        self.client.post(reverse("goals:status", args=[goal.pk]), {"status": "new"}, **HX)
        self.assertEqual(goal.status_changes.count(), 1)

    def test_unknown_status_is_refused(self):
        goal = self.make_goal()
        self.assertEqual(self.client.post(reverse("goals:status", args=[goal.pk]), {"status": "flying"}, **HX).status_code, 400)
        goal.refresh_from_db()
        self.assertEqual(goal.status, "new")

    def test_log_an_update(self):  # R10
        goal = self.make_goal()
        response = self.client.post(reverse("goals:update", args=[goal.pk]), {"note": "First walk"}, **HX)
        update = goal.updates.get()
        self.assertEqual((update.note, update.current_value), ("First walk", None))
        self.assertContains(response, "First walk")

    def test_update_with_a_current_value_on_a_number_goal(self):  # R10
        goal = self.make_goal(kind=Goal.MEASURABLE, unit="kg")
        response = self.client.post(reverse("goals:update", args=[goal.pk]), {"note": "Weighed in", "current_value": "51,5"}, **HX)
        self.assertEqual(str(goal.updates.get().current_value), "51.50")
        self.assertContains(response, "Weighed in (now 51.5 kg)")

    def test_state_goals_ignore_a_current_value(self):  # R10
        goal = self.make_goal()
        self.client.post(reverse("goals:update", args=[goal.pk]), {"note": "ok", "current_value": "5"}, **HX)
        self.assertIsNone(goal.updates.get().current_value)
        self.assertNotContains(self.card(goal, "?open=1"), 'name="current_value"')

    def test_empty_update_is_refused_and_keeps_the_typing(self):  # R10
        goal = self.make_goal(kind=Goal.MEASURABLE, unit="kg")
        response = self.client.post(reverse("goals:update", args=[goal.pk]), {"note": "  ", "current_value": "5"}, **HX)
        self.assertContains(response, "Please write what happened.")
        self.assertContains(response, 'value="5"')
        self.assertEqual(goal.updates.count(), 0)

    def test_bad_current_value_is_explained(self):
        goal = self.make_goal(kind=Goal.MEASURABLE, unit="kg")
        response = self.client.post(reverse("goals:update", args=[goal.pk]), {"note": "x", "current_value": "heavy"}, **HX)
        self.assertContains(response, "must be a number")
        self.assertEqual(goal.updates.count(), 0)

    def test_updates_and_status_changes_share_one_history_newest_first(self):  # R10
        goal = self.make_goal()
        services.set_status(goal, "in_progress")
        services.add_update(goal, "Went well")
        texts = [i["text"] for i in services.history(goal)]
        self.assertEqual(texts, ["Went well", "Status set to In progress", "Status set to New"])

    def test_long_history_entries_can_be_expanded(self):
        goal = self.make_goal()
        services.add_update(goal, "word " * 30)
        self.assertContains(self.card(goal, "?open=1"), '<details class="history-item">')

    def test_short_entries_are_plain(self):
        goal = self.make_goal()
        services.add_update(goal, "Short one")
        self.assertNotContains(self.card(goal, "?open=1"), "<details")


class MigrationTests(TestCase):
    def test_state_text_is_folded_into_the_description(self):
        """The old state text becomes the description, and nothing the user typed is lost."""
        migration = importlib.import_module("goals.migrations.0004_one_description_and_ongoing_goals")

        class Row:
            def __init__(self, description, state_text):
                self.description, self.state_text, self.saved = description, state_text, False

            def save(self, update_fields):
                self.saved = True

        rows = [Row("", "Calm"), Row("Run", "Be fit"), Row("Same", "Same"), Row("Only description", "")]

        class FakeManager:
            def exclude(self, state_text):
                return [r for r in rows if r.state_text != state_text]

        class FakeGoal:
            objects = FakeManager()

        class FakeApps:
            def get_model(self, app, name):
                return FakeGoal

        migration.merge_state_text_into_description(FakeApps(), None)
        self.assertEqual([r.description for r in rows], ["Calm", "Run\n\nBe fit", "Same", "Only description"])


class AreaGoalRowTests(GoalTestCase):
    def test_each_goal_has_edit_and_remove_and_add_is_an_icon(self):
        goal = self.make_goal()
        response = self.client.get(reverse("vision:setup-vision") + f"?open={self.area.pk}")
        self.assertContains(response, f'aria-label="Edit goal {goal.title}"')
        self.assertContains(response, reverse("goals:detail", args=[goal.pk]) + "?remove=1")
        self.assertContains(response, 'class="icon-add" aria-label="Add goal"')
