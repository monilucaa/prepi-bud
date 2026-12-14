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


class TodayTests(HabitTestCase):
    def setUp(self):
        super().setUp()
        from datetime import timedelta

        from . import checkins

        self.checkins = checkins
        self.today = checkins.today()
        self.yesterday = self.today - timedelta(days=1)
        self.monday = checkins.week_start(self.today)

    def page(self, day=None):
        url = reverse("core:today") + (f"?day={day.isoformat()}" if day else "")
        return self.client.get(url)

    def check(self, habit, day=None, **extra):
        data = {"day": (day or self.today).isoformat(), **extra}
        return self.client.post(reverse("habits:plan-check", args=[habit.pk]), data, **HX)

    def test_no_habits_shows_the_prompt(self):  # R26
        response = self.page()
        self.assertContains(response, "No habits for today yet")
        self.assertContains(response, reverse("habits:list"))

    def test_daily_habits_are_cards_and_weekly_ones_sit_in_this_week(self):  # R24
        daily = self.make(name="Walk", frequency="daily", times=1)
        weekly = self.make(name="Lift", frequency="weekly", times=3)
        plan = self.checkins.plan(self.user, self.today)
        self.assertEqual([i["habit"] for i in plan["daily"]], [daily])
        self.assertEqual([i["habit"] for i in plan["weekly"]], [weekly])
        response = self.page()
        self.assertContains(response, "This week")
        self.assertContains(response, "Lift 0 of 3")
        self.assertNotContains(response, "No habits for today yet")

    def test_each_card_shows_its_goal_when_it_has_one(self):  # R24
        goal = Goal.objects.first()
        self.make(name="Walk", goal=goal)
        self.assertContains(self.page(), goal.title)

    def test_one_tap_checks_and_a_second_unchecks(self):  # R21
        habit = self.make()
        self.assertContains(self.check(habit), 'aria-pressed="true"')
        self.assertEqual(habit.logs.get().count, 1)
        self.assertContains(self.check(habit), 'aria-pressed="false"')
        self.assertEqual(habit.logs.get().count, 0)

    def test_a_past_day_can_be_marked_and_a_future_day_cannot(self):  # R21
        from datetime import timedelta

        habit = self.make()
        self.check(habit, self.yesterday)
        self.assertEqual(habit.logs.get(logged_on=self.yesterday).count, 1)
        response = self.client.post(reverse("habits:plan-check", args=[habit.pk]), {"day": (self.today + timedelta(days=1)).isoformat()}, **HX)
        self.assertEqual(response.status_code, 200)  # a future day is read as today
        self.assertFalse(habit.logs.filter(logged_on=self.today + timedelta(days=1)).exists())

    def test_future_days_in_the_strip_are_not_links(self):  # R21
        html = self.page().content.decode()
        future = html.count('class="week-day is-future"')
        self.assertEqual(future, 6 - self.today.weekday())

    def test_picking_an_earlier_day_shows_that_day(self):  # R21
        habit = self.make()
        self.check(habit, self.yesterday)
        response = self.page(self.yesterday)
        self.assertContains(response, 'aria-pressed="true"')
        self.assertContains(response, "Back to today")
        self.assertContains(response, f"{self.yesterday:%A}&#x27;s plan")

    def test_a_weekly_habit_counts_per_calendar_week_from_monday(self):  # R23
        habit = self.make(frequency="weekly", times=3)
        self.check(habit, self.monday)
        self.check(habit, self.today) if self.today != self.monday else None
        item = self.checkins.plan(self.user, self.today)["weekly"][0]
        self.assertEqual(item["week_total"], 1 if self.today == self.monday else 2)
        # a check-off from last week does not count
        from datetime import timedelta
        self.check(habit, self.monday - timedelta(days=1))
        self.assertEqual(self.checkins.plan(self.user, self.today)["weekly"][0]["week_total"], item["week_total"])

    def test_a_counted_habit_uses_plus_and_minus(self):  # R14, R21
        habit = self.make(name="Plants", frequency="weekly", times=30)
        self.assertTrue(habit.is_countable)
        self.check(habit, op="inc")
        self.check(habit, op="inc")
        self.check(habit, op="dec")
        self.assertEqual(habit.logs.get().count, 1)
        for _ in range(3):
            self.check(habit, op="dec")
        self.assertEqual(habit.logs.get().count, 0)  # never below zero
        self.assertContains(self.page(), "of 30 this week")

    def test_twice_a_day_is_counted_and_done_at_the_target(self):
        habit = self.make(name="Stretch", frequency="daily", times=2)
        self.check(habit, op="inc")
        self.assertFalse(self.checkins.plan(self.user, self.today)["daily"][0]["done"])
        self.check(habit, op="inc")
        self.assertTrue(self.checkins.plan(self.user, self.today)["daily"][0]["done"])

    def test_paused_done_and_cancelled_habits_are_not_on_the_plan(self):  # R33
        for status in ["paused", "done", "cancelled"]:
            habit = self.make(name=status)
            services.set_status(habit, status)
        self.assertFalse(self.checkins.plan(self.user, self.today)["has_habits"])

    def test_a_habit_steps_aside_while_its_goal_is_paused_dropped_or_removed(self):  # R13
        goal = Goal.objects.first()
        self.make(goal=goal)
        for change in [lambda: goal_services.set_status(goal, "paused"), lambda: goal_services.set_status(goal, "dropped")]:
            change()
            self.assertFalse(self.checkins.plan(self.user, self.today)["has_habits"])
            goal_services.set_status(goal, "in_progress")
            self.assertTrue(self.checkins.plan(self.user, self.today)["has_habits"])
        goal_services.archive_goal(goal)
        self.assertFalse(self.checkins.plan(self.user, self.today)["has_habits"])

    def test_must_haves_come_first(self):
        self.make(name="Nice", priority="nice")
        self.make(name="Must", priority="must")
        names = [i["habit"].name for i in self.checkins.plan(self.user, self.today)["daily"]]
        self.assertEqual(names, ["Must", "Nice"])

    def test_nothing_is_checked_for_a_habit_that_is_not_active(self):
        habit = self.make()
        services.set_status(habit, "paused")
        self.assertEqual(self.check(habit).status_code, 404)


    # "No, I have not met this today" (R21) ----------------------------------------------------------------

    def log_of(self, habit, day=None):
        from .models import HabitLog

        return HabitLog.objects.get(habit=habit, logged_on=day or self.today)

    def test_a_daily_habit_can_be_answered_with_no_and_a_second_press_takes_it_back(self):  # R21
        habit = self.make(name="Protein")
        response = self.check(habit, op="no")
        self.assertContains(response, "Protein not met")
        self.assertContains(response, "Not met")
        log = self.log_of(habit)
        self.assertEqual((log.not_met, log.count), (True, 0))
        self.check(habit, op="no")
        self.assertFalse(self.log_of(habit).not_met)
        self.assertNotContains(self.page(), "Not met</span>")

    def test_no_is_different_from_not_answering(self):  # R21
        habit = self.make(name="Protein")
        self.assertNotContains(self.page(), 'aria-pressed="true"')
        self.check(habit, op="no")
        html = self.page().content.decode()
        self.assertIn('class="check check-no is-no"', html)
        self.assertNotIn('class="check is-done"', html)

    def test_no_replaces_a_tick_and_a_tick_replaces_no(self):  # R21
        habit = self.make(name="Protein")
        self.check(habit)
        self.check(habit, op="no")
        log = self.log_of(habit)
        self.assertEqual((log.count, log.not_met), (0, True))
        self.check(habit)
        log = self.log_of(habit)
        self.assertEqual((log.count, log.not_met), (1, False))

    def test_no_can_be_given_for_a_past_day_but_not_a_future_one(self):  # R21
        from datetime import timedelta

        habit = self.make(name="Protein")
        self.check(habit, day=self.yesterday, op="no")
        self.assertTrue(self.log_of(habit, self.yesterday).not_met)
        response = self.check(habit, day=self.today + timedelta(days=1), op="no")
        self.assertTrue(self.log_of(habit, self.today).not_met)  # a future day means today
        self.assertEqual(response.status_code, 200)

    def test_only_a_habit_ticked_once_a_day_offers_no(self):  # R21
        ticked = self.make(name="Protein")
        counted = self.make(name="Water", times=8)
        weekly = self.make(name="Strength", frequency="weekly", times=3)
        html = self.page().content.decode()
        self.assertIn("Protein not met", html)
        self.assertNotIn("Water not met", html)
        self.assertNotIn("Strength not met", html)
        for habit in (counted, weekly):
            self.assertEqual(self.check(habit, op="no").status_code, 400)

    def test_the_gratefulness_habit_has_no_no_button(self):  # R22
        self.adopt(HabitTemplate.objects.get(key="gratefulness"))
        self.assertNotIn("not met", self.page().content.decode())

    def test_not_met_counts_as_not_achieved_on_progress(self):  # R40
        from core import progress

        habit = self.make(name="Protein")
        self.check(habit, op="no")
        cell = progress.day_cell([habit], progress.load_logs([habit]), self.today)
        self.assertEqual(cell["text"], "0/1")


class GratitudeTests(HabitTestCase):
    def setUp(self):
        super().setUp()
        from . import checkins

        self.checkins = checkins
        self.today = checkins.today()
        self.habit = self.adopt(HabitTemplate.objects.get(key="gratefulness")) and Habit.objects.get()

    def add(self, text, day=None):
        return self.client.post(reverse("habits:plan-entry-add", args=[self.habit.pk]), {"day": (day or self.today).isoformat(), "text": text}, **HX)

    def test_only_the_gratefulness_card_has_the_entry_field(self):  # R20, R22
        other = self.make(name="Walk")
        html = self.client.get(reverse("core:today")).content.decode()
        self.assertEqual(html.count("I'm grateful for..."), 1)
        self.assertTrue(self.habit.has_entries and not other.has_entries)

    def test_entries_are_saved_at_once_and_counted(self):  # R22
        self.assertContains(self.add("my family"), "1 of 3")
        self.assertContains(self.add("sunshine"), "2 of 3")
        self.assertContains(self.client.get(reverse("core:today")), "sunshine")

    def test_more_than_three_entries_are_fine_and_none_is_fine(self):  # R22
        for text in ["a", "b", "c", "d"]:
            self.add(text)
        self.assertContains(self.client.get(reverse("core:today")), "4 of 3")
        response = self.client.post(reverse("habits:plan-check", args=[self.habit.pk]), {"day": self.today.isoformat()}, **HX)
        self.assertContains(response, 'aria-pressed="true"')  # done with no extra entries needed

    def test_done_works_with_no_entries(self):  # R22
        self.client.post(reverse("habits:plan-check", args=[self.habit.pk]), {"day": self.today.isoformat()}, **HX)
        self.assertEqual(self.habit.logs.get().count, 1)

    def test_an_empty_entry_is_refused(self):
        self.assertContains(self.add("   "), "Please write something first.")

    def test_entries_can_be_edited_and_removed_for_a_past_day(self):  # R22
        from datetime import timedelta

        day = self.today - timedelta(days=1)
        self.add("first", day)
        entry = self.habit.logs.get(logged_on=day).entries.get()
        self.client.post(reverse("habits:plan-entry-update", args=[entry.pk]), {"day": day.isoformat(), "text": "changed"}, **HX)
        entry.refresh_from_db()
        self.assertEqual(entry.text, "changed")
        self.client.post(reverse("habits:plan-entry-remove", args=[entry.pk]), {"day": day.isoformat()}, **HX)
        self.assertEqual(self.habit.logs.get(logged_on=day).entries.count(), 0)


class DoneForTodayTests(HabitTestCase):
    def setUp(self):
        super().setUp()
        from . import checkins

        self.today = checkins.today()
        self.checkins = checkins

    def close(self, day=None):
        return self.client.post(reverse("habits:plan-close"), {"day": (day or self.today).isoformat()}, **HX)

    def test_pressing_closes_the_day_and_again_reopens_it(self):  # R34
        self.assertContains(self.close(), 'aria-pressed="true"')
        self.assertTrue(self.user.day_closures.filter(day=self.today).exists())
        self.assertContains(self.close(), 'aria-pressed="false"')
        self.assertFalse(self.user.day_closures.exists())

    def test_ticking_every_habit_does_not_close_the_day(self):  # R34
        habit = self.make()
        self.client.post(reverse("habits:plan-check", args=[habit.pk]), {"day": self.today.isoformat()}, **HX)
        self.assertFalse(self.user.day_closures.exists())

    def test_closing_does_not_tick_anything(self):  # R34
        habit = self.make()
        self.close()
        self.assertEqual(habit.logs.count(), 0)

    def test_a_closed_day_is_marked_in_the_strip(self):  # R34
        self.close()
        self.assertContains(self.client.get(reverse("core:today")), "is-closed")

    def test_the_label_is_for_the_day_on_a_past_day(self):  # R34
        from datetime import timedelta

        yesterday = self.today - timedelta(days=1)
        self.assertContains(self.client.get(reverse("core:today")), "Done for today")
        self.assertContains(self.client.get(reverse("core:today") + f"?day={yesterday.isoformat()}"), "Done for the day")

    def test_the_week_strip_and_coming_soon_are_shown(self):  # R25
        response = self.client.get(reverse("core:today"))
        self.assertContains(response, "Your week so far")
        self.assertContains(response, "Coming soon")
