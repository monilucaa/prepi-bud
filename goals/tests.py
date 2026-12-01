from django.test import TestCase
from django.urls import reverse

from core.services import complete_onboarding, get_default_user
from vision import services as vision_services

from . import services
from .models import Goal


class GoalTestCase(TestCase):
    def setUp(self):
        self.user = get_default_user()
        vision_services.ensure_default_dimensions(self.user)
        self.area = vision_services.active_dimensions(self.user).first()

    def make_goal(self, **kwargs):
        defaults = dict(dimension=self.area, title="Walk more", kind=Goal.STATE, state_text="Walk daily")
        defaults.update(kwargs)
        return Goal.objects.create(**defaults)


class SampleGoalTests(GoalTestCase):
    def test_three_sample_goals_appear_on_first_visit(self):  # R12
        response = self.client.get(reverse("goals:list"))
        for title in ["Keep or improve strength", "Nourishing your body", "Live happily and in line with your identity"]:
            self.assertContains(response, title)
        self.assertEqual(Goal.objects.count(), 3)

    def test_samples_are_grouped_under_their_areas(self):  # R7, R12
        groups = {g["dimension"].name: [x.title for x in g["goals"]] for g in (self.client.get(reverse("goals:list")).context["groups"])}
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

    def test_setup_shows_continue_and_finishes_onboarding(self):
        response = self.client.get(reverse("goals:list"))
        self.assertContains(response, reverse("onboarding:finish"))
        self.assertContains(response, reverse("vision:setup-vision"))  # back link

    def test_after_setup_there_is_no_continue_and_back_goes_to_today(self):
        complete_onboarding(self.user)
        response = self.client.get(reverse("goals:list"))
        self.assertNotContains(response, reverse("onboarding:finish"))
        self.assertContains(response, f'href="{reverse("core:today")}"')


class AddGoalTests(GoalTestCase):
    def post(self, **data):
        base = {"dimension": self.area.pk, "title": "Reach a comfortable weight", "kind": "measurable", "unit": "kg"}
        base.update(data)
        return self.client.post(reverse("goals:new"), base)

    def test_form_opens(self):
        response = self.client.get(reverse("goals:new"))
        self.assertContains(response, "Add a goal")
        self.assertContains(response, ">Physical health and energy<")

    def test_add_a_measurable_goal(self):  # R7, R8
        response = self.post(start_value="52", target_value="50", target_date="2027-03-31", description="Feel good")
        goal = Goal.objects.get(title="Reach a comfortable weight")
        self.assertRedirects(response, reverse("goals:detail", args=[goal.pk]))
        self.assertEqual((goal.kind, goal.unit, str(goal.start_value), str(goal.target_value)), ("measurable", "kg", "52.00", "50.00"))
        self.assertEqual(str(goal.target_date), "2027-03-31")
        self.assertEqual(goal.status, "new")  # R9

    def test_start_target_and_date_are_optional(self):  # R8
        self.post()
        goal = Goal.objects.get(title="Reach a comfortable weight")
        self.assertIsNone(goal.start_value)
        self.assertIsNone(goal.target_date)

    def test_add_a_state_goal(self):  # R8
        self.post(kind="state", unit="", state_text="Feel calm most days", title="Calm")
        goal = Goal.objects.get(title="Calm")
        self.assertEqual((goal.kind, goal.state_text), ("state", "Feel calm most days"))

    def test_switching_to_state_drops_number_fields(self):  # R8
        self.post(kind="state", unit="kg", start_value="5", state_text="Calm", title="Calm")
        goal = Goal.objects.get(title="Calm")
        self.assertEqual(goal.unit, "")
        self.assertIsNone(goal.start_value)

    def test_name_is_required(self):
        response = self.post(title="  ")
        self.assertContains(response, "Please give the goal a name.")
        self.assertEqual(Goal.objects.count(), 0)

    def test_measurable_goal_needs_a_unit(self):
        response = self.post(unit="")
        self.assertContains(response, "Please say what you measure")

    def test_state_goal_needs_a_description(self):
        response = self.post(kind="state", state_text="")
        self.assertContains(response, "Please describe the state")

    def test_bad_number_is_explained(self):
        response = self.post(target_value="abc")
        self.assertContains(response, "Target:")
        self.assertEqual(Goal.objects.count(), 0)

    def test_area_can_be_preselected(self):
        other = vision_services.active_dimensions(self.user)[2]
        response = self.client.get(reverse("goals:new") + f"?area={other.pk}")
        self.assertContains(response, f'value="{other.pk}" selected')

    def test_cannot_add_to_a_removed_area(self):
        vision_services.archive_dimension(self.area)
        response = self.post()
        self.assertEqual(Goal.objects.count(), 0)
        self.assertEqual(response.status_code, 200)


class DetailEditRemoveTests(GoalTestCase):
    def test_details_show_the_goal(self):  # R7
        goal = self.make_goal(kind=Goal.MEASURABLE, unit="kg", start_value=52, target_value=50, target_date="2027-03-31", description="Feel good")
        response = self.client.get(reverse("goals:detail", args=[goal.pk]))
        self.assertContains(response, "Walk more")
        self.assertContains(response, "From 52 kg to 50 kg by 31 March 2027")
        self.assertContains(response, "Feel good")
        self.assertContains(response, "New")

    def test_details_show_a_state(self):
        goal = self.make_goal()
        self.assertContains(self.client.get(reverse("goals:detail", args=[goal.pk])), "Walk daily")

    def test_edit_saves_changes(self):  # R7
        goal = self.make_goal()
        response = self.client.post(reverse("goals:edit", args=[goal.pk]), {
            "dimension": self.area.pk, "title": "Walk a lot", "kind": "state", "state_text": "Walk daily"})
        self.assertRedirects(response, reverse("goals:detail", args=[goal.pk]))
        goal.refresh_from_db()
        self.assertEqual(goal.title, "Walk a lot")

    def test_edit_form_is_prefilled(self):
        goal = self.make_goal()
        response = self.client.get(reverse("goals:edit", args=[goal.pk]))
        self.assertContains(response, "Edit goal")
        self.assertContains(response, 'value="Walk more"')
        self.assertContains(response, "Walk daily")

    def test_edit_can_move_a_goal_to_another_area(self):  # R7
        goal = self.make_goal()
        other = vision_services.active_dimensions(self.user)[1]
        self.client.post(reverse("goals:edit", args=[goal.pk]), {
            "dimension": other.pk, "title": "Walk more", "kind": "state", "state_text": "x"})
        goal.refresh_from_db()
        self.assertEqual(goal.dimension, other)

    def test_edit_with_errors_keeps_the_goal(self):
        goal = self.make_goal()
        response = self.client.post(reverse("goals:edit", args=[goal.pk]), {"dimension": self.area.pk, "title": "", "kind": "state", "state_text": "x"})
        self.assertContains(response, "Please give the goal a name.")
        goal.refresh_from_db()
        self.assertEqual(goal.title, "Walk more")

    def test_remove_asks_first(self):
        goal = self.make_goal()
        response = self.client.get(reverse("goals:detail", args=[goal.pk]) + "?remove=1")
        self.assertContains(response, "Remove this goal?")
        self.assertNotContains(self.client.get(reverse("goals:detail", args=[goal.pk])), "Remove this goal?")

    def test_remove_archives_not_deletes(self):  # R7, R29
        goal = self.make_goal()
        response = self.client.post(reverse("goals:remove", args=[goal.pk]))
        self.assertRedirects(response, reverse("goals:list"))
        goal.refresh_from_db()
        self.assertIsNotNone(goal.archived_at)
        self.assertEqual(self.client.get(reverse("goals:detail", args=[goal.pk])).status_code, 404)
        self.assertNotContains(self.client.get(reverse("goals:list")), "Walk more")

    def test_remove_needs_a_post(self):
        goal = self.make_goal()
        self.assertEqual(self.client.get(reverse("goals:remove", args=[goal.pk])).status_code, 405)

    def test_removed_goals_cannot_be_edited(self):
        goal = self.make_goal()
        services.archive_goal(goal)
        self.assertEqual(self.client.get(reverse("goals:edit", args=[goal.pk])).status_code, 404)

    def test_unknown_goal_is_404(self):
        self.assertEqual(self.client.get(reverse("goals:detail", args=[999])).status_code, 404)


class TargetSummaryTests(GoalTestCase):
    def test_summaries(self):  # R8
        g = Goal(kind=Goal.MEASURABLE, unit="kg")
        self.assertEqual(g.target_summary, "Measured in kg")
        g.target_value = 50
        self.assertEqual(g.target_summary, "Reach 50 kg")
        g.start_value = 52.5
        self.assertEqual(g.target_summary, "From 52.5 kg to 50 kg")
        self.assertEqual(Goal(kind=Goal.STATE, state_text="Calm").target_summary, "Calm")


class StatusAndUpdateTests(GoalTestCase):
    def test_new_goal_starts_new_with_a_status_record(self):  # R9
        self.client.post(reverse("goals:new"), {"dimension": self.area.pk, "title": "G", "kind": "state", "state_text": "x"})
        goal = Goal.objects.get(title="G")
        self.assertEqual([c.status for c in goal.status_changes.all()], ["new"])

    def test_sample_goals_have_a_status_record(self):  # R9, R12
        self.client.get(reverse("goals:list"))
        self.assertEqual(Goal.objects.first().status_changes.count(), 1)

    def test_status_is_a_dropdown_with_the_current_one_selected(self):
        goal = self.make_goal()
        response = self.client.get(reverse("goals:detail", args=[goal.pk]))
        self.assertContains(response, "<select")
        self.assertContains(response, '<option value="new" selected>New</option>')
        for label in ["In progress", "Achieved", "Paused", "Dropped"]:
            self.assertContains(response, label)

    def test_changing_status_is_saved_and_dated(self):  # R9
        goal = self.make_goal()
        self.client.post(reverse("goals:status", args=[goal.pk]), {"status": "paused"})
        goal.refresh_from_db()
        self.assertEqual(goal.status, "paused")
        self.assertEqual(goal.status_changes.count(), 1)
        self.assertEqual(goal.status_changes.first().status, "paused")
        self.assertContains(self.client.get(reverse("goals:detail", args=[goal.pk])), "Status set to Paused")

    def test_same_status_adds_no_history(self):  # R9
        goal = self.make_goal()
        self.client.post(reverse("goals:status", args=[goal.pk]), {"status": "new"})
        self.assertEqual(goal.status_changes.count(), 0)

    def test_unknown_status_is_refused(self):
        goal = self.make_goal()
        response = self.client.post(reverse("goals:status", args=[goal.pk]), {"status": "flying"})
        self.assertEqual(response.status_code, 400)
        goal.refresh_from_db()
        self.assertEqual(goal.status, "new")

    def test_log_an_update(self):  # R10
        goal = self.make_goal()
        response = self.client.post(reverse("goals:update", args=[goal.pk]), {"note": "First walk"})
        self.assertRedirects(response, reverse("goals:detail", args=[goal.pk]))
        update = goal.updates.get()
        self.assertEqual(update.note, "First walk")
        self.assertIsNone(update.current_value)
        self.assertContains(self.client.get(reverse("goals:detail", args=[goal.pk])), "First walk")

    def test_update_with_a_current_value_on_a_measurable_goal(self):  # R10
        goal = self.make_goal(kind=Goal.MEASURABLE, unit="kg")
        self.client.post(reverse("goals:update", args=[goal.pk]), {"note": "Weighed in", "current_value": "51,5"})
        self.assertEqual(str(goal.updates.get().current_value), "51.50")
        self.assertContains(self.client.get(reverse("goals:detail", args=[goal.pk])), "Weighed in (now 51.5 kg)")

    def test_state_goals_ignore_a_current_value(self):  # R10
        goal = self.make_goal()
        self.client.post(reverse("goals:update", args=[goal.pk]), {"note": "ok", "current_value": "5"})
        self.assertIsNone(goal.updates.get().current_value)
        self.assertNotContains(self.client.get(reverse("goals:detail", args=[goal.pk])), 'name="current_value"')

    def test_empty_update_is_refused_and_keeps_the_typing(self):  # R10
        goal = self.make_goal(kind=Goal.MEASURABLE, unit="kg")
        response = self.client.post(reverse("goals:update", args=[goal.pk]), {"note": "  ", "current_value": "5"})
        self.assertContains(response, "Please write what happened.")
        self.assertContains(response, 'value="5"')
        self.assertEqual(goal.updates.count(), 0)

    def test_bad_current_value_is_explained(self):
        goal = self.make_goal(kind=Goal.MEASURABLE, unit="kg")
        response = self.client.post(reverse("goals:update", args=[goal.pk]), {"note": "x", "current_value": "heavy"})
        self.assertContains(response, "must be a number")
        self.assertEqual(goal.updates.count(), 0)

    def test_updates_and_status_changes_share_one_history_newest_first(self):  # R10
        goal = self.make_goal()
        services.set_status(goal, "in_progress")
        services.add_update(goal, "Went well")
        texts = [i["text"] for i in services.history(goal)]
        self.assertEqual(texts, ["Went well", "Status set to In progress"])

    def test_long_entries_can_be_expanded(self):
        goal = self.make_goal()
        services.add_update(goal, "word " * 30)
        response = self.client.get(reverse("goals:detail", args=[goal.pk]))
        self.assertContains(response, '<details class="history-item">')

    def test_short_entries_are_plain(self):
        goal = self.make_goal()
        services.add_update(goal, "Short one")
        self.assertNotContains(self.client.get(reverse("goals:detail", args=[goal.pk])), "<details")
