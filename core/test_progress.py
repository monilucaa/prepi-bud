"""Progress: consistency, goal movement, highlights and the weekly review (R27, R35 to R44)."""
from datetime import date, datetime, time, timedelta
from decimal import Decimal
from unittest import mock

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from core import progress
from core.models import RecapDismissal
from core.services import get_default_user
from goals.models import Goal, GoalStatusChange, GoalUpdate
from habits import services as habit_services
from habits.models import Habit, HabitLog, LogEntry
from vision import services as vision_services

SUNDAY = date(2026, 12, 13)
HX = {"HTTP_HX_REQUEST": "true"}


def aware(day):
    return timezone.make_aware(datetime.combine(day, time(8, 0)))


class ProgressTestCase(TestCase):
    today = SUNDAY

    def setUp(self):
        self.user = get_default_user()
        vision_services.ensure_default_dimensions(self.user)
        self.dimension = self.user.dimensions.first()
        patcher = mock.patch.object(progress, "today", side_effect=lambda: self.today)
        patcher.start()
        self.addCleanup(patcher.stop)

    def habit(self, name="Walk", adopted=date(2026, 11, 1), **kwargs):
        defaults = dict(name=name, priority="must", frequency="daily", times=1)
        defaults.update(kwargs)
        habit = habit_services.create_habit(self.user, **defaults)
        Habit.objects.filter(pk=habit.pk).update(created_at=aware(adopted))
        habit.refresh_from_db()
        return habit

    def log(self, habit, day, count=1):
        return HabitLog.objects.create(habit=habit, logged_on=day, count=count)

    def goal(self, title="Run 5 km", created=date(2026, 11, 2), **kwargs):
        defaults = dict(dimension=self.dimension, title=title, kind="measurable", unit="km", start_value=Decimal("2"),
                        target_value=Decimal("5"), status=Goal.IN_PROGRESS)
        defaults.update(kwargs)
        goal = Goal.objects.create(**defaults)
        Goal.objects.filter(pk=goal.pk).update(created_at=aware(created))
        goal.refresh_from_db()
        return goal

    def update(self, goal, day, value, note="Went well."):
        return GoalUpdate.objects.create(goal=goal, date=day, note=note, current_value=Decimal(str(value)))

    def state(self, **kwargs):
        return progress.State(**kwargs)


class HabitCountTests(ProgressTestCase):
    def test_level_thresholds(self):  # R40
        self.assertEqual(progress.level(0, 0), "none")
        self.assertEqual(progress.level(0, 5), "zero")
        self.assertEqual(progress.level(2, 5), "part")
        self.assertEqual(progress.level(4, 5), "most")
        self.assertEqual(progress.level(5, 5), "all")

    def test_a_day_square_counts_daily_habits_achieved_out_of_due(self):  # R40
        a, b = self.habit("A"), self.habit("B")
        self.habit("Weekly", frequency="weekly", times=3)  # a weekly habit is not part of a day's square
        self.log(a, date(2026, 12, 10))
        cell = progress.day_cell(progress.shown_habits(self.user), progress.load_logs(progress.shown_habits(self.user)), date(2026, 12, 10))
        self.assertEqual(cell["text"], "1/2")
        self.assertEqual(cell["level"], "most")
        self.assertIn("1 of 2 habits achieved", cell["label"])

    def test_future_days_and_days_before_adoption_are_not_counted(self):  # R27, R40
        habit = self.habit(adopted=date(2026, 12, 10))
        logs = progress.load_logs([habit])
        self.assertEqual(progress.day_cell([habit], logs, date(2026, 12, 9))["level"], "none")
        self.assertEqual(progress.day_cell([habit], logs, date(2026, 12, 14))["level"], "future")
        self.assertEqual(progress.window(habit, logs, date(2026, 12, 1), date(2026, 12, 13)), (0, 4))

    def test_completed_is_capped_at_due(self):  # R40
        habit = self.habit()
        self.log(habit, date(2026, 12, 10), count=5)
        self.assertEqual(progress.window(habit, progress.load_logs([habit]), date(2026, 12, 10), date(2026, 12, 10)), (1, 1))

    def test_a_counted_daily_habit_is_due_its_target_every_day(self):  # R23
        habit = self.habit("Water", times=8)
        self.log(habit, date(2026, 12, 10), count=6)
        self.assertEqual(progress.window(habit, progress.load_logs([habit]), date(2026, 12, 10), date(2026, 12, 10)), (6, 8))

    def test_a_weekly_habit_is_due_its_weekly_target(self):  # R23
        habit = self.habit("Strength", frequency="weekly", times=3)
        for day in (date(2026, 12, 8), date(2026, 12, 10)):
            self.log(habit, day)
        logs = progress.load_logs([habit])
        self.assertEqual(progress.window(habit, logs, date(2026, 12, 7), date(2026, 12, 13)), (2, 3))

    def test_the_week_rate_over_several_weeks_adds_up_week_by_week(self):  # R27
        habit = self.habit("Strength", frequency="weekly", times=3)
        for day in (date(2026, 12, 1), date(2026, 12, 2), date(2026, 12, 3), date(2026, 12, 8)):
            self.log(habit, day)
        logs = progress.load_logs([habit])
        self.assertEqual(progress.window(habit, logs, date(2026, 11, 30), date(2026, 12, 13)), (4, 6))

    def test_habits_are_ordered_by_priority_and_removed_ones_are_not_listed(self):  # R27
        nice = self.habit("Nice", priority="nice")
        must = self.habit("Must", priority="must")
        gone = self.habit("Gone", priority="must")
        habit_services.archive_habit(gone)
        habit_services.set_status(self.habit("Stopped"), "cancelled")
        self.assertEqual([h.name for h in progress.shown_habits(self.user)], ["Must", "Nice"])

    def test_completion_days_need_the_full_daily_target(self):
        habit = self.habit("Water", times=2)
        self.log(habit, date(2026, 12, 9), count=2)
        self.log(habit, date(2026, 12, 10), count=1)
        self.assertEqual(progress.completion_days(habit, progress.load_logs([habit])), [date(2026, 12, 9)])


class HabitTrendTests(ProgressTestCase):  # R27
    def card(self, habit, range_key="1"):
        return progress.habit_cards([habit], progress.load_logs([habit]), self.state(range_key=range_key))[0]

    def test_colour_bands_follow_the_share(self):
        self.assertEqual([progress.band(p) for p in (100, 80, 79, 50, 49, 0)], ["good", "good", "mid", "mid", "low", "low"])

    def test_up_against_the_previous_period(self):
        habit = self.habit()
        for i in range(7):
            self.log(habit, date(2026, 12, 7) + timedelta(days=i))
        for i in range(3):
            self.log(habit, date(2026, 11, 30) + timedelta(days=i))
        card = self.card(habit)
        self.assertEqual((card["pct"], card["band"]), (100, "good"))
        self.assertEqual(card["trend"]["dir"], "up")
        self.assertEqual(card["trend"]["text"], "\u25b2 57%")
        self.assertNotIn("point", card["trend"]["text"])

    def test_down_and_no_change(self):
        habit = self.habit()
        for i in range(7):
            self.log(habit, date(2026, 11, 30) + timedelta(days=i))
        self.assertEqual(self.card(habit)["trend"]["text"], "\u25bc 100%")
        for i in range(7):
            self.log(habit, date(2026, 12, 7) + timedelta(days=i))
        self.assertEqual(self.card(habit)["trend"]["dir"], "flat")

    def test_no_arrow_for_all_time_or_without_a_previous_period(self):
        habit = self.habit()
        self.log(habit, date(2026, 12, 7))
        self.assertIsNone(self.card(habit, "all")["trend"])
        newer = self.habit("New", adopted=date(2026, 12, 7))
        self.assertIsNone(self.card(newer)["trend"])  # adopted this week, nothing before it

    def test_the_card_shows_the_colour_and_the_arrow_but_no_points(self):
        habit = self.habit()
        for i in range(7):
            self.log(habit, date(2026, 12, 7) + timedelta(days=i))
        response = self.client.get(reverse("core:progress") + "?range=1")
        self.assertContains(response, 'class="pg-pct band-good"')
        self.assertContains(response, "trend-up")
        self.assertContains(response, "Green is 80% or more")


class WeekAndMonthTests(ProgressTestCase):
    def test_this_week_compares_with_last_week(self):  # R36, R40
        habit = self.habit()
        for day in (date(2026, 12, 1), date(2026, 12, 2)):  # last week: 2 of 7
            self.log(habit, day)
        for i in range(7):  # this week: all 7
            self.log(habit, date(2026, 12, 7) + timedelta(days=i))
        card = progress.week_card([habit], progress.load_logs([habit]), set())
        self.assertEqual(card["percent"], 100)
        self.assertEqual(card["comparison"], "up 71 points")
        self.assertEqual([c["letter"] for c in card["cells"]], list("MTWTFSS"))

    def test_a_lower_week_is_never_framed_as_a_loss(self):  # R36
        habit = self.habit()
        for i in range(7):
            self.log(habit, date(2026, 11, 30) + timedelta(days=i))
        self.log(habit, date(2026, 12, 7))
        card = progress.week_card([habit], progress.load_logs([habit]), set())
        self.assertEqual(card["comparison"], "last week was 100%")

    def test_month_calendar_has_a_row_per_week_with_its_total(self):  # R40
        habit = self.habit()
        for d in (1, 2, 3, 4):
            self.log(habit, date(2026, 12, d))
        card = progress.month_card([habit], progress.load_logs([habit]), self.state(), set())
        self.assertEqual(card["title"], "December")
        self.assertEqual(len(card["weeks"]), 5)
        first = card["weeks"][0]
        self.assertIsNone(first["cells"][0])  # 30 Nov is outside December
        self.assertEqual(first["cells"][1]["text"], "1/1")
        self.assertEqual(first["total"], "67%")  # 4 of the 6 days of that week that are in December
        self.assertEqual(card["weeks"][-1]["total"], "–")  # nothing happened yet
        self.assertTrue(card["weeks"][-1]["cells"][0]["future"])

    def test_month_navigation_stops_at_the_first_month_and_the_current_one(self):  # R40
        habit = self.habit(adopted=date(2026, 11, 2))
        logs = progress.load_logs([habit])
        december = progress.month_card([habit], logs, self.state(), set())
        self.assertTrue(december["can_prev"])
        self.assertFalse(december["can_next"])
        november = progress.month_card([habit], logs, self.state(month=date(2026, 11, 1)), set())
        self.assertEqual(november["title"], "November")
        self.assertFalse(november["can_prev"])
        self.assertTrue(november["can_next"])
        too_far = progress.month_card([habit], logs, self.state(month=date(2027, 3, 1)), set())
        self.assertEqual(too_far["title"], "December")

    def test_the_day_a_goal_was_achieved_carries_a_star(self):  # R41
        habit = self.habit()
        goal = self.goal(status=Goal.ACHIEVED)
        GoalStatusChange.objects.create(goal=goal, status=Goal.ACHIEVED)
        GoalStatusChange.objects.filter(goal=goal).update(created_at=aware(date(2026, 12, 9)))
        stars = progress.goals_section(self.user, self.state())["stars"]
        self.assertEqual(stars, {date(2026, 12, 9)})
        cell = progress.day_cell([habit], {habit.pk: {}}, date(2026, 12, 9), stars)
        self.assertTrue(cell["star"])


class GoalTests(ProgressTestCase):
    def test_progress_for_a_goal_that_goes_down(self):  # spec: how it is calculated
        goal = self.goal(unit="kg", start_value=Decimal("52"), target_value=Decimal("50"))
        self.update(goal, date(2026, 12, 1), 51)
        self.assertAlmostEqual(progress.goal_progress(goal), 0.5)

    def test_start_is_the_first_update_when_the_goal_has_none(self):
        goal = self.goal(start_value=None, target_value=Decimal("10"))
        self.update(goal, date(2026, 11, 5), 2)
        self.update(goal, date(2026, 12, 5), 6)
        self.assertAlmostEqual(progress.goal_progress(goal), 0.5)
        self.assertAlmostEqual(progress.goal_progress(goal, as_of=date(2026, 11, 30)), 0.0)

    def test_a_goal_without_a_number_has_no_progress(self):
        self.assertIsNone(progress.goal_progress(self.goal(kind="state", start_value=None, target_value=None)))

    def test_on_track_ahead_and_behind(self):  # spec: on track
        goal = self.goal(created=date(2026, 12, 1), target_date=date(2026, 12, 21))  # 12 of 20 days gone: 60%
        self.assertEqual(progress.on_track_label(goal, 0.9), "ahead")
        self.assertEqual(progress.on_track_label(goal, 0.55), "on track")
        self.assertEqual(progress.on_track_label(goal, 0.2), "behind")
        self.assertEqual(progress.on_track_label(self.goal(target_date=None), 0.5), "")

    def test_the_headline_counts_scored_goals_that_are_achieved_or_on_track(self):  # R37
        achieved = self.goal("Pull-up", kind="state", start_value=None, target_value=None, status=Goal.ACHIEVED)
        run = self.goal("Run", created=date(2026, 12, 1), target_date=date(2026, 12, 21))
        self.update(run, date(2026, 12, 12), 3.5)  # 50%, near the 60% elapsed
        behind = self.goal("Swim", created=date(2026, 12, 1), target_date=date(2026, 12, 21))
        self.goal("Be calmer", kind="state", start_value=None, target_value=None)  # not scored
        self.goal("Paused one", status=Goal.PAUSED)
        section = progress.goals_section(self.user, self.state())
        self.assertEqual(section["scored"], 3)
        self.assertEqual(section["headline"], "2 / 3 goals achieved or on track")
        self.assertEqual(section["counts"], "0 new · 3 in progress · 1 achieved · 1 paused · 0 dropped")

    def test_goals_are_grouped_by_area_in_the_order_of_the_vision(self):  # R37
        second = self.user.dimensions.all()[1]
        self.goal("Second area goal", dimension=second)
        self.goal("First area goal")
        areas = progress.goals_section(self.user, self.state())["areas"]
        self.assertEqual([a["name"] for a in areas], [self.dimension.name, second.name])

    def test_a_goal_shows_its_movement_for_the_chosen_range(self):  # R37
        goal = self.goal(created=date(2026, 11, 2))
        self.update(goal, date(2026, 11, 10), 2.5)
        self.update(goal, date(2026, 12, 11), 3.5)
        four = progress.goal_view(goal, self.state(range_key="4"))
        self.assertIn("50%", four["text"])
        self.assertIn("2 to 5 km, now 3.5 km", four["text"])
        self.assertIn("up 33 points in 4 weeks", four["text"])
        self.assertEqual(four["pct"], 50)
        everything = progress.goal_view(goal, self.state(range_key="all"))
        self.assertIn("up 50 points since you started", everything["text"])
        week = progress.goal_view(goal, self.state(range_key="1"))
        self.assertIn("up 33 points this week", week["text"])

    def test_an_achieved_goal_has_a_full_bar_and_says_when(self):  # R41
        goal = self.goal(status=Goal.ACHIEVED, created=date(2026, 11, 5))
        GoalStatusChange.objects.create(goal=goal, status=Goal.ACHIEVED)
        GoalStatusChange.objects.filter(goal=goal).update(created_at=aware(date(2026, 12, 9)))
        view = progress.goal_view(goal, self.state())
        self.assertEqual(view["pct"], 100)
        self.assertEqual(view["text"], "Achieved on 9 Dec, 34 days from start")

    def test_a_goal_without_a_number_shows_its_latest_update(self):  # R37
        goal = self.goal("Nourish", kind="state", start_value=None, target_value=None)
        GoalUpdate.objects.create(goal=goal, date=date(2026, 12, 5), note="Planned meals.")
        view = progress.goal_view(goal, self.state())
        self.assertFalse(view["has_bar"])
        self.assertEqual(view["text"], "No number for this goal. Latest update: 5 Dec")

    def test_paused_and_dropped_goals_show_their_status_and_no_bar(self):  # R37
        view = progress.goal_view(self.goal(status=Goal.PAUSED), self.state())
        self.assertEqual((view["has_bar"], view["text"]), (False, "Paused"))


class HighlightsTests(ProgressTestCase):
    def test_the_tenth_completion_is_a_milestone_and_the_next_one_is_shown(self):  # R42
        habit = self.habit("Strength training")
        for i in range(10):
            self.log(habit, date(2026, 12, 3) + timedelta(days=i))
        data = progress.highlights([habit], progress.load_logs([habit]), [], self.state())
        titles = [i["title"] for i in data["items"]]
        self.assertIn("10th Strength training", titles)
        self.assertEqual(data["items"][-1], {"title": "Next: 25th Strength training", "meta": "10 of 25", "muted": True})
        milestone = next(i for i in data["items"] if i["title"].startswith("10th"))
        self.assertEqual(milestone["meta"], "12 Dec")

    def test_milestones_outside_the_chosen_range_drop_out(self):  # R42
        habit = self.habit("Walk")
        for i in range(10):
            self.log(habit, date(2026, 10, 1) + timedelta(days=i))
        data = progress.highlights([habit], progress.load_logs([habit]), [], self.state(range_key="4"))
        self.assertNotIn("10th Walk", [i["title"] for i in data["items"]])
        data = progress.highlights([habit], progress.load_logs([habit]), [], self.state(range_key="all"))
        self.assertIn("10th Walk", [i["title"] for i in data["items"]])

    def test_the_first_full_week_is_a_milestone(self):  # R42
        habit = self.habit("Strength", frequency="weekly", times=2, adopted=date(2026, 11, 30))
        self.log(habit, date(2026, 12, 1))
        self.log(habit, date(2026, 12, 3))
        data = progress.highlights([habit], progress.load_logs([habit]), [], self.state())
        self.assertIn({"title": "First full week: Strength", "meta": "6 Dec", "muted": False}, data["items"])

    def test_a_goal_passing_fifty_percent_is_a_milestone(self):  # R42
        goal = self.goal()
        self.update(goal, date(2026, 12, 2), 2.8)
        self.update(goal, date(2026, 12, 11), 3.5)
        rows = progress.goal_milestones([goal])
        self.assertEqual(sorted(r["title"] for r in rows), ["Run 5 km passed 25%", "Run 5 km passed 50%"])
        self.assertEqual(next(r for r in rows if "50%" in r["title"])["day"], date(2026, 12, 11))

    def test_the_best_week_needs_two_weeks_to_compare(self):  # R36
        habit = self.habit(adopted=date(2026, 12, 7))
        self.log(habit, date(2026, 12, 7))
        self.assertIsNone(progress.best_week([habit], progress.load_logs([habit])))
        habit = self.habit("Other", adopted=date(2026, 11, 30))
        for i in range(7):
            self.log(habit, date(2026, 12, 7) + timedelta(days=i))
        self.assertEqual(progress.best_week([habit], progress.load_logs([habit])), date(2026, 12, 7))

    def test_a_goal_achieved_in_the_last_four_weeks_gets_the_celebration_card(self):  # R41
        goal = self.goal("Do a first pull-up", status=Goal.ACHIEVED, created=date(2026, 11, 5))
        GoalStatusChange.objects.create(goal=goal, status=Goal.ACHIEVED)
        GoalStatusChange.objects.filter(goal=goal).update(created_at=aware(date(2026, 12, 9)))
        card = progress.highlights([], {}, [goal], self.state())["card"]
        self.assertEqual(card["title"], "Do a first pull-up")
        self.assertEqual(card["meta"], f"{self.dimension.name} · 9 Dec · 34 days from start")
        GoalStatusChange.objects.filter(goal=goal).update(created_at=aware(date(2026, 10, 20)))
        self.assertIsNone(progress.highlights([], {}, [goal], self.state())["card"])

    def test_with_nothing_positive_to_say_the_list_is_hidden(self):  # R36
        self.assertFalse(progress.highlights([], {}, [], self.state())["show"])


class WeeklyReviewTests(ProgressTestCase):
    def week_of_checkoffs(self, start=date(2026, 12, 7), days=5):
        habit = self.habit("Strength training", adopted=date(2026, 11, 1))
        for i in range(days):
            self.log(habit, start + timedelta(days=i))
        return habit

    def review(self):
        habits = progress.shown_habits(self.user)
        return progress.weekly_review(self.user, habits, progress.load_logs(habits))

    def test_shown_on_sunday_with_the_check_offs_and_the_habit_that_went_best(self):  # R43
        self.week_of_checkoffs()
        review = self.review()
        self.assertEqual(review["range"], "7 to 13 Dec")
        self.assertIn("5 check-offs, and Strength training went best, 5 of 7.", review["text"])

    def test_shown_on_monday_for_the_week_that_ended(self):  # R43
        self.week_of_checkoffs()
        self.today = date(2026, 12, 14)
        self.assertEqual(self.review()["range"], "7 to 13 Dec")

    def test_not_shown_on_the_other_days(self):  # R43
        self.week_of_checkoffs()
        self.today = date(2026, 12, 9)
        self.assertIsNone(self.review())

    def test_an_empty_week_gets_an_invitation_not_a_reproach(self):  # R43
        self.habit()
        text = self.review()["text"]
        self.assertIn("One check-off today", text)
        for word in ("miss", "fail", "broke"):
            self.assertNotIn(word, text.lower())

    def test_dismissing_it_hides_it_for_that_week_only(self):  # R43
        self.week_of_checkoffs()
        progress.dismiss_review(self.user, date(2026, 12, 7))
        self.assertIsNone(self.review())
        self.today = date(2026, 12, 20)
        self.assertEqual(self.review()["range"], "14 to 20 Dec")


class ProgressScreenTests(ProgressTestCase):
    def get(self, query="", **extra):
        return self.client.get(reverse("core:progress") + query, **extra)

    def test_state_links_keep_what_is_open(self):
        state = progress.State(range_key="12", habit=3, cal=True)
        self.assertEqual(state.url(), "?range=12&habit=3&cal=1")
        self.assertEqual(state.url(habit=0, range="4"), "?cal=1")
        self.assertEqual(progress.State(habit=3, week=date(2026, 11, 30)).url(), "?habit=3&week=2026-11-30")
        self.assertEqual(progress.State(habit=3, week=date(2026, 12, 7)).url(), "?habit=3")  # this week is the default
        self.assertEqual(progress.State().url(), "?")
        parsed = progress.State.from_query({"range": "nonsense", "habit": "x", "month": "2026-11", "cal": "1"})
        self.assertEqual((parsed.range_key, parsed.habit, parsed.month, parsed.cal), ("4", 0, date(2026, 11, 1), True))

    def test_empty_state_points_to_habits_and_shows_no_calendars(self):  # R39
        response = self.get()
        self.assertContains(response, "Your progress will grow here")
        self.assertContains(response, reverse("habits:list"))
        self.assertNotContains(response, "Monthly overview")

    def test_empty_state_points_to_today_when_nothing_was_recorded_yet(self):  # R39
        self.habit()
        response = self.get()
        self.assertContains(response, reverse("core:today"))
        self.assertNotContains(response, "This week")

    def test_the_screen_shows_the_week_the_month_and_the_habits(self):  # R27, R40
        habit = self.habit("Strength training")
        for i in range(3):
            self.log(habit, date(2026, 12, 8) + timedelta(days=i))
        response = self.get()
        for text in ("Progress", "This week", "Monthly overview", "Habits", "Strength training", "Squares show habits achieved out of habits due."):
            self.assertContains(response, text)
        self.assertContains(response, 'aria-expanded="false"')
        self.assertNotContains(response, "Last 7 days")  # the habit starts closed

    def test_the_calendar_starts_closed_and_opens_in_place(self):  # R40
        self.log(self.habit(), date(2026, 12, 10))
        self.assertNotContains(self.get(), "Week total")
        response = self.get("?cal=1")
        self.assertContains(response, "Week total")
        self.assertContains(response, "Previous month")

    def test_a_past_day_opens_on_today(self):  # R40
        self.log(self.habit(), date(2026, 12, 10))
        self.assertContains(self.get(), f'{reverse("core:today")}?day=2026-12-10')

    def test_opening_a_habit_shows_its_week_with_dates_and_no_log_for_plain_ticks(self):  # R27, R38
        habit = self.habit("Walk")
        self.log(habit, date(2026, 12, 12))
        response = self.get(f"?habit={habit.pk}")
        self.assertContains(response, "This week")
        self.assertContains(response, "Sat 12 Dec: done")
        self.assertContains(response, "Previous week")
        self.assertContains(response, "Every day · 1 of ")
        self.assertNotContains(response, "pg-log")  # ticking has nothing to add to the week above

    def test_the_arrows_move_between_weeks_and_stop_at_both_ends(self):  # R27
        habit = self.habit("Walk", adopted=date(2026, 11, 20))
        self.log(habit, date(2026, 12, 2))
        logs = progress.load_logs([habit])
        view = progress.week_view(habit, logs, self.state(habit=habit.pk))
        self.assertEqual((view["title"], view["can_prev"], view["can_next"]), ("This week", True, False))
        self.assertEqual([d["number"] for d in view["days"]], list(range(7, 14)))
        earlier = progress.week_view(habit, logs, self.state(habit=habit.pk, week=date(2026, 11, 30)))
        self.assertEqual(earlier["title"], "30 Nov to 6 Dec")
        self.assertEqual(earlier["days"][2]["level"], "all")  # Wed 2 Dec
        self.assertEqual(earlier["days"][0]["level"], "zero")
        first = progress.week_view(habit, logs, self.state(habit=habit.pk, week=date(2026, 11, 16)))
        self.assertEqual(first["title"], "16 to 22 Nov")
        self.assertFalse(first["can_prev"])
        self.assertEqual(first["days"][0]["level"], "none")  # before the habit was adopted
        self.assertEqual(first["days"][6]["level"], "zero")
        self.assertEqual(progress.week_view(habit, logs, self.state(week=date(2027, 1, 4)))["title"], "This week")

    def test_the_week_in_the_address_is_kept_by_the_arrows(self):  # R27
        habit = self.habit("Walk", adopted=date(2026, 11, 20))
        self.log(habit, date(2026, 12, 2))
        response = self.get(f"?habit={habit.pk}&week=2026-11-30")
        self.assertContains(response, "30 Nov to 6 Dec")
        self.assertContains(response, f'hx-get="?habit={habit.pk}"')  # the next week is this week, the default
        self.assertContains(response, f"?habit={habit.pk}&amp;week=2026-11-23")

    def test_only_a_habit_with_written_entries_has_a_log_that_scrolls(self):  # R38, R22
        template = habit_services.HabitTemplate.objects.get(key="gratefulness")
        habit = habit_services.adopt(self.user, template)
        Habit.objects.filter(pk=habit.pk).update(created_at=aware(date(2026, 11, 1)))
        for i in range(12):
            log = self.log(habit, date(2026, 12, 12) - timedelta(days=i))
            LogEntry.objects.create(log=log, text=f"Reason {i}")
        response = self.get(f"?habit={habit.pk}")
        self.assertContains(response, "pg-loglist")
        self.assertContains(response, "Reason 0")
        self.assertContains(response, "Reason 11")
        self.assertContains(response, "12 Dec")

    def test_the_range_changes_the_numbers_for_habits_and_goals(self):  # R27, R37
        habit = self.habit("Walk")
        for i in range(7):
            self.log(habit, date(2026, 12, 7) + timedelta(days=i))
        goal = self.goal()
        self.update(goal, date(2026, 12, 11), 3.5)
        self.assertContains(self.get("?range=1"), 'band-good">100%</span> this week')
        self.assertContains(self.get("?range=1"), "up 50 points this week")
        self.assertContains(self.get("?range=4"), 'band-low">25%</span> in 4 weeks')
        self.assertContains(self.get("?range=all"), "since you started")

    def test_a_partial_request_for_htmx_returns_only_the_body(self):
        self.log(self.habit(), date(2026, 12, 10))
        full = self.get()
        part = self.get("?cal=1", **HX)
        self.assertContains(full, "<html")
        self.assertNotContains(part, "<html")
        self.assertContains(part, 'id="progress-body"')

    def test_goals_show_after_the_habits_with_the_summary(self):  # R37
        self.log(self.habit(), date(2026, 12, 10))
        self.goal("Do a first pull-up", status=Goal.ACHIEVED, kind="state", start_value=None, target_value=None)
        response = self.get()
        self.assertContains(response, "1 / 1 goals achieved or on track")
        self.assertContains(response, self.dimension.name)
        html = response.content.decode()
        self.assertLess(html.index("pg-habit-"), html.index("pg-goal-"))

    def test_goals_still_show_when_there_are_no_habits_yet(self):  # R39
        self.goal()
        response = self.get()
        self.assertContains(response, "Your progress will grow here")
        self.assertContains(response, "Run 5 km")

    def test_opening_a_goal_shows_its_updates_and_no_edit_link(self):  # R37
        goal = self.goal()
        self.update(goal, date(2026, 12, 11), 3.5, note="Ran 3.5 km with one short walk.")
        response = self.get(f"?goal={goal.pk}")
        self.assertContains(response, "Ran 3.5 km with one short walk.")
        self.assertNotContains(response, "Open goal")

    def test_dismissing_the_review_is_saved(self):  # R43
        self.log(self.habit(), date(2026, 12, 10))
        self.assertContains(self.get(), "Your week in review")
        response = self.client.post(reverse("core:progress-dismiss-recap"), {"week": "2026-12-07"}, **HX)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(RecapDismissal.objects.filter(user=self.user, week_start=date(2026, 12, 7)).exists())
        self.assertNotContains(self.get(), "Your week in review")

    def test_the_menu_marks_progress(self):
        self.assertContains(self.get(), 'aria-current="page"')
