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
        return self.client.get(reverse("goals:detail", args=[goal.pk]) + query, **HX)


class SampleGoalTests(GoalTestCase):
    def test_three_sample_goals_appear_on_first_visit(self):  # R12
        response = self.client.get(reverse("goals:list"))
        for title in ["Keep or improve strength", "Nourishing your body", "Live happily and in line with your identity"]:
            self.assertContains(response, title)
        self.assertEqual(Goal.objects.count(), 3)

    def test_samples_describe_the_state_in_the_description(self):  # R12
        self.client.get(reverse("goals:list"))
        self.assertTrue(all(g.description for g in Goal.objects.all()))

    def test_samples_are_grouped_under_their_areas(self):  # R7, R12
        groups = {g["dimension"].name: [c["goal"].title for c in g["goals"]] for g in self.client.get(reverse("goals:list")).context["groups"]}
        self.assertEqual(groups["Physical health and energy"], ["Keep or improve strength", "Nourishing your body"])
        self.assertEqual(groups["Mental and emotional wellbeing"], ["Live happily and in line with your identity"])

    def test_samples_are_added_only_once(self):  # R12
        self.client.get(reverse("goals:list"))
        for goal in Goal.objects.all():
            services.archive_goal(goal)
        self.client.get(reverse("goals:list"))
        self.assertEqual(Goal.objects.count(), 3)
        self.assertNotContains(self.client.get(reverse("goals:list")), "Nourishing your body")

    def test_sample_for_a_removed_area_is_skipped(self):  # R4, R12
        vision_services.archive_dimension(vision_services.active_dimensions(self.user).get(name="Physical health and energy"))
        self.client.get(reverse("goals:list"))
        self.assertEqual(Goal.objects.count(), 1)

    def test_sample_goals_have_a_status_record(self):  # R9, R12
        self.client.get(reverse("goals:list"))
        self.assertEqual(Goal.objects.first().status_changes.count(), 1)

    def test_setup_shows_continue_and_finishes_onboarding(self):
        response = self.client.get(reverse("goals:list"))
        self.assertContains(response, reverse("onboarding:finish"))
        self.assertContains(response, reverse("vision:setup-vision"))  # back link
        self.assertNotContains(response, 'aria-label="Main"')  # no menu during setup (R32)

    def test_after_setup_there_is_a_menu_and_no_continue(self):  # R32
        complete_onboarding(self.user)
        response = self.client.get(reverse("goals:list"))
        self.assertNotContains(response, reverse("onboarding:finish"))
        self.assertContains(response, 'aria-label="Main"')


class ExpandableListTests(GoalTestCase):
    def test_goals_are_closed_in_the_list(self):  # R7
        goal = self.make_goal()
        response = self.client.get(reverse("goals:list"))
        self.assertContains(response, 'aria-expanded="false"')
        self.assertNotContains(response, "Log an update")
        self.assertContains(response, f'hx-get="{reverse("goals:detail", args=[goal.pk])}?open=1"')

    def test_opening_a_goal_shows_everything_in_place(self):  # R7, R9, R10
        goal = self.make_goal(kind=Goal.MEASURABLE, unit="km", start_value=5, target_value=10, target_date=date(2027, 3, 31), description="Run easily")
        response = self.card(goal, "?open=1")
        self.assertContains(response, "Run easily")
        self.assertContains(response, "From 5 km to 10 km · By 31 March 2027")
        self.assertContains(response, "Log an update")
        self.assertContains(response, "<select")
        self.assertContains(response, reverse("goals:edit", args=[goal.pk]))

    def test_closing_a_goal_returns_the_closed_card(self):
        goal = self.make_goal()
        response = self.card(goal)
        self.assertContains(response, 'aria-expanded="false"')
        self.assertNotContains(response, "Log an update")

    def test_list_can_open_a_goal_straight_away(self):
        goal = self.make_goal()
        response = self.client.get(reverse("goals:list") + f"?open={goal.pk}")
        self.assertContains(response, "Log an update")

    def test_opening_without_htmx_goes_to_the_list(self):
        goal = self.make_goal()
        response = self.client.get(reverse("goals:detail", args=[goal.pk]))
        self.assertRedirects(response, reverse("goals:list") + f"?open={goal.pk}")

    def test_an_ongoing_goal_says_so(self):  # R8
        goal = self.make_goal()
        self.assertContains(self.card(goal, "?open=1"), "Ongoing")

    def test_a_state_goal_has_no_number_line(self):  # R8
        goal = self.make_goal(target_date=date(2026, 12, 31))
        response = self.card(goal, "?open=1")
        self.assertContains(response, "By 31 December 2026")
        self.assertNotContains(response, "Measured in")


class AddGoalTests(GoalTestCase):
    def post(self, **data):
        base = {"dimension": self.area.pk, "title": "Reach a comfortable weight", "kind": "measurable", "unit": "kg"}
        base.update(data)
        return self.client.post(reverse("goals:new"), base)

    def test_form_has_one_description_and_an_optional_date(self):  # R7, R8
        response = self.client.get(reverse("goals:new"))
        self.assertContains(response, "Add a goal")
        self.assertContains(response, ">Physical health and energy<")
        self.assertContains(response, "Describe the state you want to reach")
        self.assertContains(response, "Leave it empty if this is something you want to keep doing")
        self.assertNotContains(response, "state_text")
        self.assertEqual(response.content.decode().count("<textarea"), 1)

    def test_add_a_number_goal(self):  # R7, R8
        response = self.post(start_value="52", target_value="50", target_date="2027-03-31", description="Feel good")
        goal = Goal.objects.get(title="Reach a comfortable weight")
        self.assertRedirects(response, reverse("goals:list") + f"?open={goal.pk}")
        self.assertEqual((goal.kind, goal.unit, str(goal.start_value), str(goal.target_value)), ("measurable", "kg", "52.00", "50.00"))
        self.assertEqual(goal.target_date, date(2027, 3, 31))
        self.assertEqual(goal.description, "Feel good")
        self.assertEqual(goal.status, "new")  # R9

    def test_start_target_and_date_are_optional(self):  # R8
        self.post()
        goal = Goal.objects.get(title="Reach a comfortable weight")
        self.assertIsNone(goal.start_value)
        self.assertIsNone(goal.target_date)  # no date means ongoing

    def test_add_a_state_goal_needs_only_a_name(self):  # R8
        response = self.post(kind="state", unit="", title="Calm")
        self.assertEqual(response.status_code, 302)
        goal = Goal.objects.get(title="Calm")
        self.assertEqual((goal.kind, goal.description), ("state", ""))

    def test_a_state_goal_can_have_a_target_date(self):  # R8
        self.post(kind="state", unit="", title="Calm", target_date="2026-12-31")
        self.assertEqual(Goal.objects.get(title="Calm").target_date, date(2026, 12, 31))

    def test_switching_to_state_drops_number_fields_but_keeps_the_date(self):  # R8
        self.post(kind="state", unit="kg", start_value="5", target_value="9", title="Calm", target_date="2026-12-31")
        goal = Goal.objects.get(title="Calm")
        self.assertEqual(goal.unit, "")
        self.assertIsNone(goal.start_value)
        self.assertIsNone(goal.target_value)
        self.assertEqual(goal.target_date, date(2026, 12, 31))

    def test_name_is_required(self):
        response = self.post(title="  ")
        self.assertContains(response, "Please give the goal a name.")
        self.assertEqual(Goal.objects.count(), 0)

    def test_number_goal_needs_a_unit(self):  # R8
        self.assertContains(self.post(unit=""), "Please say what you measure")

    def test_bad_number_is_explained(self):
        response = self.post(target_value="abc")
        self.assertContains(response, "Target:")
        self.assertEqual(Goal.objects.count(), 0)

    def test_area_can_be_preselected(self):
        other = vision_services.active_dimensions(self.user)[2]
        self.assertContains(self.client.get(reverse("goals:new") + f"?area={other.pk}"), f'value="{other.pk}" selected')

    def test_cannot_add_to_a_removed_area(self):
        vision_services.archive_dimension(self.area)
        response = self.post()
        self.assertEqual(Goal.objects.count(), 0)
        self.assertEqual(response.status_code, 200)

    def test_new_goal_has_a_first_status_record(self):  # R9
        self.post()
        self.assertEqual([c.status for c in Goal.objects.get().status_changes.all()], ["new"])


class EditRemoveTests(GoalTestCase):
    def test_edit_form_is_prefilled(self):  # R7
        goal = self.make_goal()
        response = self.client.get(reverse("goals:edit", args=[goal.pk]))
        self.assertContains(response, "Edit goal")
        self.assertContains(response, 'value="Walk more"')
        self.assertContains(response, "Walk daily")

    def test_edit_saves_changes_and_returns_to_the_open_goal(self):  # R7
        goal = self.make_goal()
        response = self.client.post(reverse("goals:edit", args=[goal.pk]), {
            "dimension": self.area.pk, "title": "Walk a lot", "kind": "state", "description": "Walk every day"})
        self.assertRedirects(response, reverse("goals:list") + f"?open={goal.pk}")
        goal.refresh_from_db()
        self.assertEqual((goal.title, goal.description), ("Walk a lot", "Walk every day"))

    def test_edit_can_clear_the_date_to_make_a_goal_ongoing(self):  # R8
        goal = self.make_goal(target_date=date(2026, 12, 31))
        self.client.post(reverse("goals:edit", args=[goal.pk]), {
            "dimension": self.area.pk, "title": "Walk more", "kind": "state", "target_date": ""})
        goal.refresh_from_db()
        self.assertIsNone(goal.target_date)

    def test_edit_can_move_a_goal_to_another_area(self):  # R7
        goal = self.make_goal()
        other = vision_services.active_dimensions(self.user)[1]
        self.client.post(reverse("goals:edit", args=[goal.pk]), {"dimension": other.pk, "title": "Walk more", "kind": "state"})
        goal.refresh_from_db()
        self.assertEqual(goal.dimension, other)

    def test_edit_with_errors_keeps_the_goal(self):
        goal = self.make_goal()
        response = self.client.post(reverse("goals:edit", args=[goal.pk]), {"dimension": self.area.pk, "title": "", "kind": "state"})
        self.assertContains(response, "Please give the goal a name.")
        goal.refresh_from_db()
        self.assertEqual(goal.title, "Walk more")

    def test_remove_asks_first(self):
        goal = self.make_goal()
        response = self.card(goal, "?remove=1")
        self.assertContains(response, "Remove \"Walk more\"?")
        goal.refresh_from_db()
        self.assertIsNone(goal.archived_at)

    def test_remove_archives_not_deletes(self):  # R7, R29
        goal = self.make_goal()
        response = self.client.post(reverse("goals:remove", args=[goal.pk]), **HX)
        self.assertEqual(response["HX-Redirect"], reverse("goals:list"))
        goal.refresh_from_db()
        self.assertIsNotNone(goal.archived_at)
        self.assertEqual(self.card(goal).status_code, 404)
        self.assertNotContains(self.client.get(reverse("goals:list")), "Walk more")

    def test_remove_needs_a_post(self):
        goal = self.make_goal()
        self.assertEqual(self.client.get(reverse("goals:remove", args=[goal.pk])).status_code, 405)

    def test_removed_goals_cannot_be_edited(self):
        goal = self.make_goal()
        services.archive_goal(goal)
        self.assertEqual(self.client.get(reverse("goals:edit", args=[goal.pk])).status_code, 404)

    def test_unknown_goal_is_404(self):
        self.assertEqual(self.client.get(reverse("goals:detail", args=[999]), **HX).status_code, 404)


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
        self.assertContains(response, 'aria-expanded="true"')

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
