from django.test import TestCase
from django.urls import reverse

from core.services import complete_onboarding, get_default_user
from goals import services as goal_services
from vision import services as vision_services

from goals.models import Goal

from .models import Habit, HabitTemplate
from . import services

HX = {"HTTP_HX_REQUEST": "true"}


class HabitTestCase(TestCase):
    def setUp(self):
        self.user = get_default_user()
        vision_services.ensure_default_dimensions(self.user)
        goal_services.ensure_sample_goals(self.user)
        self.template = HabitTemplate.objects.get(key="strength-training")

    def adopt(self, template=None, **data):
        template = template or self.template
        return self.client.post(reverse("habits:adopt", args=[template.pk]), data, **HX)

    def make(self, **kwargs):
        defaults = dict(name="Evening stretch", priority="good", frequency="daily")
        defaults.update(kwargs)
        return services.create_habit(self.user, **defaults)


class PredefinedHabitTests(HabitTestCase):
    def test_three_predefined_habits_are_records_with_evidence(self):  # R15, R17-R19
        self.assertEqual(list(HabitTemplate.objects.values_list("name", flat=True)), ["Strength training", "Mostly whole foods", "Gratefulness"])
        for t in HabitTemplate.objects.all():
            self.assertGreaterEqual(t.evidence.count(), 2)

    def test_suggested_targets_and_priorities(self):  # R14, R16-R19
        got = {t.key: (t.priority, t.frequency, t.target) for t in HabitTemplate.objects.all()}
        self.assertEqual(got["strength-training"], ("must", "weekly", 3))
        self.assertEqual(got["mostly-whole-foods"], ("must", "daily", 5))
        self.assertEqual(got["gratefulness"], ("good", "daily", 3))

    def test_list_shows_all_three_closed_with_title_and_frequency(self):  # R14, R20
        response = self.client.get(reverse("habits:setup"))
        for text in ["Strength training", "Mostly whole foods", "Gratefulness", "3 times a week", "Every day"]:
            self.assertContains(response, text)
        self.assertNotContains(response, "WHO 2020 guidelines")  # details stay folded
        self.assertEqual(response.content.decode().count(">Adopt<"), 3)
        self.assertEqual(Habit.objects.count(), 0)  # nothing exists until adopted (R33)

    def test_an_unadopted_habit_opens_with_goal_evidence_and_frequency(self):  # R17, R20
        response = self.client.get(reverse("habits:template-card", args=[self.template.pk]) + "?open=1")
        for text in ["Keep or improve strength", "WHO 2020 guidelines", "Limits:", "Muscle-strengthening", "Weekly"]:
            self.assertContains(response, text)

    def test_a_card_can_start_open(self):
        self.adopt()
        habit = Habit.objects.get()
        response = self.client.get(reverse("habits:list") + f"?open=h{habit.pk}")
        self.assertContains(response, 'aria-expanded="true"')

    def test_adopt_starts_active_and_linked_to_the_sample_goal(self):  # R16, R33
        response = self.adopt()
        habit = Habit.objects.get()
        self.assertEqual((habit.status, habit.goal.title, habit.priority, habit.frequency, habit.times), ("active", "Keep or improve strength", "must", "weekly", 3))
        self.assertEqual(habit.status_changes.count(), 1)
        self.assertContains(response, "3 times a week")
        self.assertNotContains(response, ">Adopt<")

    def test_adopt_can_choose_the_frequency(self):  # R18
        template = HabitTemplate.objects.get(key="mostly-whole-foods")
        self.adopt(template, frequency="weekly")
        habit = Habit.objects.get()
        self.assertEqual((habit.frequency, habit.times), ("weekly", 5))

    def test_adopting_twice_makes_one_habit(self):
        self.adopt()
        self.adopt()
        self.assertEqual(Habit.objects.count(), 1)

    def test_adopt_without_the_sample_goal_has_no_goal(self):  # R14
        for g in self.user.dimensions.first().goals.all():
            goal_services.archive_goal(g)
        self.adopt()
        self.assertIsNone(Habit.objects.get().goal)

    def test_a_removed_predefined_habit_can_be_adopted_again(self):
        self.adopt()
        services.archive_habit(Habit.objects.get())
        self.assertContains(self.client.get(reverse("habits:setup")), ">Adopt<", count=3)


class CreateHabitTests(HabitTestCase):
    def post(self, **data):
        base = {"name": "Evening stretch", "priority": "good", "frequency": "weekly", "times": "4", "goal": ""}
        base.update(data)
        return self.client.post(reverse("habits:new"), base)

    def test_form_has_the_fields_and_goal_is_optional(self):  # R14
        response = self.client.get(reverse("habits:new"))
        for text in ["Create a habit", "Goal it supports", "(optional)", "No goal", ">Name<", "Priority", "P0", "Times", "per", ">Day<", ">Week<", ">Save<", ">Cancel<"]:
            self.assertContains(response, text)

    def test_create_without_a_goal(self):  # R14
        self.assertRedirects(self.post(), reverse("habits:setup"), fetch_redirect_response=False)
        habit = Habit.objects.get()
        self.assertEqual((habit.name, habit.goal, habit.template, habit.status, habit.times), ("Evening stretch", None, None, "active", 4))
        self.assertEqual(habit.status_changes.count(), 1)

    def test_create_with_a_goal(self):  # R14
        goal = Goal.objects.first()
        self.post(goal=goal.pk)
        self.assertEqual(Habit.objects.get().goal, goal)

    def test_name_is_required(self):
        self.assertContains(self.post(name="  "), "Please give the habit a name.")
        self.assertEqual(Habit.objects.count(), 0)

    def test_times_can_be_large_for_a_count_goal(self):  # R14
        self.post(name="Eat 30 different plants", times="30")
        habit = Habit.objects.get()
        self.assertEqual((habit.frequency, habit.times, habit.target_text), ("weekly", 30, "30 times a week"))

    def test_times_can_be_more_than_once_a_day(self):  # R14
        self.post(name="Stretch", frequency="daily", times="2")
        self.assertEqual(Habit.objects.get().target_text, "2 times a day")

    def test_times_must_be_a_sensible_number(self):
        self.assertContains(self.post(times="0"), "Choose a number from 1 to 999.")
        self.assertContains(self.post(times="1000"), "Choose a number from 1 to 999.")

    def test_blank_times_follow_the_frequency(self):
        self.post(times="", frequency="daily")
        self.assertEqual(Habit.objects.get().times, 1)

    def test_custom_habits_look_like_predefined_ones(self):  # R15, R20
        self.make()
        response = self.client.get(reverse("habits:setup"))
        self.assertContains(response, "Evening stretch")
        self.assertContains(response, "Every day")

    def test_after_setup_new_returns_to_the_list(self):
        complete_onboarding(self.user)
        self.assertRedirects(self.post(), reverse("habits:list"), fetch_redirect_response=False)


class StatusTests(HabitTestCase):
    def setUp(self):
        super().setUp()
        self.habit = self.make()

    def post(self, status):
        return self.client.post(reverse("habits:status", args=[self.habit.pk]), {"status": status}, **HX)

    def test_pause_resume_done_undo_each_dated(self):  # R33
        for status in ["paused", "active", "done", "active"]:
            self.post(status)
            self.habit.refresh_from_db()
            self.assertEqual(self.habit.status, status)
        self.assertEqual(self.habit.status_changes.count(), 5)

    def test_open_card_buttons_follow_the_status(self):  # R33
        self.assertContains(self.post("paused"), "Resume")
        self.assertContains(self.post("done"), "Undo")
        self.assertContains(self.post("cancelled"), "Restart")

    def test_the_card_stays_open_after_a_status_change(self):
        self.assertContains(self.post("paused"), 'aria-expanded="true"')

    def test_same_status_adds_no_history(self):
        self.post("active")
        self.assertEqual(self.habit.status_changes.count(), 1)

    def test_unknown_status_is_refused(self):
        self.assertEqual(self.post("flying").status_code, 400)

    def test_status_needs_a_post(self):
        self.assertEqual(self.client.get(reverse("habits:status", args=[self.habit.pk])).status_code, 405)

    def test_a_closed_card_shows_a_status_other_than_active(self):
        self.post("paused")
        response = self.client.get(reverse("habits:card", args=[self.habit.pk]))
        self.assertContains(response, "Every day · Paused")


class InPlaceEditTests(HabitTestCase):
    def open(self, habit):
        return self.client.get(reverse("habits:card", args=[habit.pk]) + "?open=1")

    def save(self, habit, **data):
        base = {"name": habit.name, "priority": habit.priority, "frequency": habit.frequency, "times": habit.times, "goal": ""}
        base.update(data)
        return self.client.post(reverse("habits:save", args=[habit.pk]), base, **HX)

    def test_closed_card_shows_title_and_frequency_only(self):  # R14
        habit = self.make(frequency="weekly", times=3)
        response = self.client.get(reverse("habits:card", args=[habit.pk]))
        self.assertContains(response, "Evening stretch")
        self.assertContains(response, "3 times a week")
        self.assertNotContains(response, "<textarea")

    def test_open_card_is_prefilled_with_everything(self):  # R15, R28
        self.adopt()
        habit = Habit.objects.get()
        response = self.open(habit)
        self.assertContains(response, 'value="Strength training"')  # the title is the editable name
        self.assertContains(response, "Open goal")
        self.assertContains(response, reverse("goals:detail", args=[habit.goal.pk]))
        self.assertContains(response, "Status set to Active")
        self.assertContains(response, "Why it matters")
        self.assertNotContains(response, "Habit name")

    def test_save_closes_the_card_with_the_new_values(self):  # R15
        habit = self.make()
        response = self.save(habit, name="Stretch", description="Ten minutes", priority="must", frequency="weekly", times="5")
        habit.refresh_from_db()
        self.assertEqual((habit.name, habit.description, habit.priority, habit.frequency, habit.times), ("Stretch", "Ten minutes", "must", "weekly", 5))
        self.assertContains(response, "5 times a week")
        self.assertNotContains(response, "<textarea")

    def test_save_errors_keep_the_card_open(self):
        habit = self.make()
        response = self.save(habit, name="")
        self.assertContains(response, "Please give the habit a name.")
        self.assertContains(response, "<textarea")
        habit.refresh_from_db()
        self.assertEqual(habit.name, "Evening stretch")

    def test_cancel_returns_the_closed_card(self):
        habit = self.make()
        self.assertNotContains(self.client.get(reverse("habits:card", args=[habit.pk])), "<textarea")

    def test_remove_asks_first_then_archives(self):  # R15, R29
        habit = self.make()
        response = self.client.get(reverse("habits:card", args=[habit.pk]) + "?remove=1")
        self.assertContains(response, "Remove this habit?")
        habit.refresh_from_db()
        self.assertIsNone(habit.archived_at)
        response = self.client.post(reverse("habits:remove", args=[habit.pk]), **HX)
        self.assertEqual(response.content, b"")
        habit.refresh_from_db()
        self.assertIsNotNone(habit.archived_at)
        self.assertEqual(self.client.get(reverse("habits:card", args=[habit.pk])).status_code, 404)
        self.assertNotContains(self.client.get(reverse("habits:setup")), "Evening stretch")

    def test_remove_needs_a_post(self):
        self.assertEqual(self.client.get(reverse("habits:remove", args=[self.make().pk])).status_code, 405)

    def test_the_goal_screen_lists_its_habits_and_opens_them_in_the_list(self):  # R28
        goal = Goal.objects.first()
        habit = self.make(goal=goal)
        response = self.client.get(reverse("goals:detail", args=[goal.pk]))
        self.assertContains(response, "Habits for this goal")
        self.assertContains(response, f'{reverse("habits:list")}?open=h{habit.pk}')

    def test_goal_rows_count_their_active_habits(self):
        goal = Goal.objects.first()
        self.make(goal=goal)
        paused = self.make(goal=goal, name="Other")
        services.set_status(paused, "paused")
        self.assertEqual(goal.habit_count, 1)
        response = self.client.get(reverse("vision:my-vision") + f"?open={goal.dimension_id}")
        self.assertContains(response, "1 active habit")


class SetupFlowTests(HabitTestCase):
    def test_setup_shows_dots_back_link_and_finish(self):  # R32
        response = self.client.get(reverse("habits:setup"))
        self.assertContains(response, reverse("onboarding:finish"))
        self.assertContains(response, reverse("vision:setup-vision"))
        self.assertNotContains(response, 'aria-label="Main"')

    def test_after_setup_the_list_has_the_menu_and_no_continue(self):  # R32
        complete_onboarding(self.user)
        response = self.client.get(reverse("habits:list"))
        self.assertContains(response, 'aria-label="Main"')
        self.assertNotContains(response, reverse("onboarding:finish"))

    def test_the_add_button_is_top_right_before_the_cards(self):
        html = self.client.get(reverse("habits:setup")).content.decode()
        self.assertLess(html.index('aria-label="Create your own habit"'), html.index("habit-card"))


class BackTests(HabitTestCase):
    def test_back_leads_to_the_page_you_came_from(self):
        goal = Goal.objects.first()
        referer = {"HTTP_REFERER": f"http://testserver{reverse('habits:list')}?open=h1"}
        response = self.client.get(reverse("goals:detail", args=[goal.pk]), **referer)
        self.assertContains(response, f'class="back-link" href="{reverse("habits:list")}?open=h1"')

    def test_back_survives_a_failed_save_and_ends_the_visit_there(self):
        back = reverse("vision:my-vision")
        bad = self.client.post(reverse("habits:new"), {"back": back, "name": "", "priority": "good", "frequency": "daily"})
        self.assertContains(bad, f'class="back-link" href="{back}"')
        good = self.client.post(reverse("habits:new"), {"back": back, "name": "New", "priority": "good", "frequency": "daily"})
        self.assertRedirects(good, back, fetch_redirect_response=False)

    def test_back_ignores_other_sites(self):
        response = self.client.get(reverse("habits:new") + "?back=//evil.example/x")
        self.assertNotContains(response, "evil.example")
