# Spec: PrepiBud MVP

From: `intent/intent.md` (founder). Status: draft. Journey and requirements agreed, design drafted, success measures still to define.
Skills applied: `product-management:write-spec`.

## User journey

*Agreed.*

**First visit**

1. **Welcome.** One short screen with three messages: a little prep for a healthier future you, identity first then goals then habits, and everything in one place. Below them is an expandable "Learn more" section, and a "Watch a video" slot that stays hidden until the video exists.
2. **Identity.** You write one or two sentences about who you are, with an example shown.
3. **Life vision.** The in-app explanation appears, then the seven pre-filled dimensions. You describe your best life in each one you care about, or skip it or mark it "Unsure". The whole vision is dated.
4. **Goals.** You add your own goals under each dimension. The sample goals are already there (two for physical health, one for mental wellbeing) and can be deactivated as paused or dropped. A new goal starts as "new" and is either measurable or a state.
5. **Habits.** The app offers the three predefined habits: strength training, mostly whole foods and gratefulness. They are linked to the sample goals, the ones with a must-have recommended priority are preselected, and each shows why it matters and its default frequency. You can adopt, change the frequency between daily and weekly, or skip each one. You can also create your own habits, each linked to a goal. Predefined and custom habits look and behave the same way.
6. **Today's plan** (the home screen).
   - A compact identity statement at the top on web.
   - Daily habits shown by default as cards, each showing the goal it serves, with one-tap check-off.
   - Weekly habits in a collapsed "This week" section whose header gives a one-line summary, such as "Strength: 1 of 3".
   - The gratefulness card has an entry field right on the card. You add one reason now and more later in the day, the card shows "1 of 3", and you tap "Done" when you have finished.
   - A small view of this week's progress, and a clearly labelled "coming soon" strip.

**Ongoing**

7. **Daily.** Open the app, check off the plan, add your gratitude entries, and log past days if you missed them.
8. **Anytime.** Create, edit and remove (archive) your identity, vision, goals and habits. Log a goal update, change a status, or edit your vision, which creates a new dated version. Nothing is lost.
9. **Progress.** See habit completion over time and each goal's timeline of updates, with each habit's link back to its goal and your identity always visible.

## Requirements

*Agreed. R-numbers are stable, so later sections can refer to them.*

### Welcome and safety

- **R1.** First launch shows the welcome screen with the three messages and an expandable "Learn more" section. The video slot is not shown until a video exists.
- **R2.** The welcome "Learn more" section and each predefined habit's detail view state that PrepiBud gives general lifestyle guidance, not medical advice.

### Identity and vision

- **R3.** The user can create and edit one identity statement of free text, with an example shown on the empty state.
- **R4.** The life vision starts with seven pre-filled dimensions: Physical health and energy, Mental and emotional wellbeing, Relationships and community, Career and finances, Learning and growth, Hobbies, play and joy, and Lifestyle. The user can rename or remove them and add their own.
- **R5.** Each dimension's description is optional and can be marked "Unsure". The approved explanation of what a life vision is appears before the dimensions and can be reopened from the vision page.
- **R6.** Every edit to the identity statement or a dimension's description saves a new dated version. The user can see earlier versions. An edit does not change goals or any other item.

### Goals

- **R7.** A goal belongs to one dimension. The user can create, view, edit and remove (archive) goals.
- **R8.** A goal is either measurable or a state (free text), and can be marked "Unsure". A measurable goal has a unit, and optionally a starting value, a target value and a target date. For example, losing weight from 52 to 50 kg has a starting value of 52.
- **R9.** A goal has one status: new, in progress, achieved, dropped or paused. A new goal starts as "new". The user can change the status at any time, and each change is saved with its date.
- **R10.** The user can add an update to any goal at any time. An update has a date, a note and, for a measurable goal, an optional current value.
- **R11.** The goals list can be filtered by status. The default view shows ongoing goals (new and in progress), and achieved goals can be viewed separately.
- **R12.** On first setup, three sample goals exist: *Keep or improve strength* and *Nourishing your body* under Physical health and energy, and *Live happily and in line with your identity* under Mental and emotional wellbeing. They can be edited, paused, dropped or removed like any other goal.
- **R13.** When a goal is paused, dropped or removed, its habits no longer appear in Today's plan. Reactivating the goal brings them back. All history stays.

### Habits

- **R14.** A habit has a name, an optional description, exactly one linked goal, a priority (must-have, good-to-have or nice-to-have), a frequency (daily or weekly) and a target number of times per period.
- **R15.** Predefined habits and their evidence are stored as records in the database, not hardcoded in the application. The user can create, view, edit and remove (archive) habits, and can switch any habit off and on again. Predefined and custom habits look and behave identically.
- **R16.** Each predefined habit comes with a recommended priority, which the user can change. Habits with a must-have recommended priority are highlighted and preselected when the user adopts habits. For a custom habit, the user selects the priority.
- **R17.** **Strength training:** a predefined habit linked to *Keep or improve strength*, weekly with a target of 3. Its "why it matters" view shows the following, with the limits stated:
  - The [WHO 2020 guidelines](https://www.eurekalert.org/news-releases/515930) recommend muscle-strengthening activity at moderate or greater intensity on 2 or more days a week for adults.
  - [Momma et al., British Journal of Sports Medicine, 2022](https://www.news-medical.net/news/20220301/30-60-minutesweek-of-muscle-strengthening-activities-may-lower-mortality-risk.aspx) (a summary): a meta-analysis of 16 cohort studies linking about 30 to 60 minutes a week to a 10 to 20% lower risk of death. The studies are observational and rely on self-reported activity.
  - No cited study tests 3 sessions against 2. The target of 3 is a choice above the 2-day minimum.
- **R18.** **Mostly whole foods:** a predefined habit linked to *Nourishing your body*, daily by default and switchable to weekly. Its description reads "whole, minimally processed foods, roughly 80% of the time". The user judges it, and the app does not measure it. Its "why it matters" view shows:
  - [Hall et al., Cell Metabolism, 2019](https://www.nih.gov/news-events/nih-research-matters/eating-highly-processed-foods-linked-weight-gain): an inpatient trial of 20 adults, in which an ultra-processed diet led to about 500 more calories a day than a minimally processed one.
  - [Lane et al., BMJ, 2024](https://research.bond.edu.au/en/publications/ultra-processed-food-exposure-and-adverse-health-outcomes-umbrell/): an umbrella review linking ultra-processed food to many adverse outcomes, mostly with low or very low certainty.
  - No cited study tests an 80/20 split. The ratio is a practical rule of thumb, and the habit avoids the popular term "clean eating", which is not scientific and can sound moral.
- **R19.** **Gratefulness:** a predefined habit in the mental health category, linked to *Live happily and in line with your identity*, daily by default and switchable to weekly. It is a wellbeing practice, not a treatment. Its "why it matters" view shows:
  - [Cregg and Cheavens, Journal of Happiness Studies, 2021](https://ideas.repec.org/a/spr/jhappi/v22y2021i1d10.1007_s10902-020-00236-6.html): a meta-analysis of 27 studies (3,675 participants) finding a small effect on depression and anxiety symptoms, and noting that gratitude should not replace treatment for those conditions.
  - [Lyubomirsky et al., 2005](https://www.apa.org/monitor/oct06/key) (a summary): in one six-week study of undergraduates, writing down things to be grateful for once a week worked better than three times a week. The study ran during an exam period.
- **R20.** The three predefined habits share the same card and the same detail view: name, linked goal, frequency, "why it matters" and check-off. The only difference is the gratefulness entry field (R22).

### Check-in

- **R21.** One tap or click marks a habit done for a day, and a second tap undoes it. The user can mark any past day, and cannot mark a future day. "Today" is the device's local date.
- **R22.** **Gratefulness entries.**
  - Given the gratefulness card on Today's plan, when the user types a reason and confirms, then the entry is saved immediately with its date, and the card shows the count (for example "1 of 3").
  - Given any number of entries for a day, including none, when the user taps "Done", then the habit is marked done for that day. Three entries is the suggestion, not a requirement, and the user can still add more entries.
  - The user can add, edit and remove entries for any past day, and view all entries in the habit log, by date. The habit log shows the entries of any habit, and is not specific to gratitude.
- **R23.** A weekly habit counts completions per calendar week and shows progress such as "1 of 3". Weeks start on Monday.

### Home and progress

- **R24.** Today's plan shows a compact identity statement at the top on web, then the daily habits as cards, each showing its linked goal. Weekly habits sit in a collapsed "This week" section whose header summarises their progress.
- **R25.** Today's plan has a small view of this week's progress and a clearly labelled "coming soon" strip. No control in it is clickable until the feature exists.
- **R26.** When the user has no habits adopted, Today's plan shows a prompt to adopt or create a habit.
- **R27.** The progress view shows each habit's completions over a selectable range, defaulting to the last 4 weeks, and each goal's timeline of status changes and updates in date order.
- **R28.** From any habit the user can reach its goal, the goal's dimension and the identity statement. From any goal the user can reach its habits.

### Data and platform

- **R29.** All entries persist in the database across restarts. Removing an item archives it: it is hidden by default, can be viewed and restored, and its history is kept.
- **R30.** Every record stores when it was created and last changed.
- **R31.** Every journey step is usable at a phone-width browser (360 px) and at desktop width.

## Design

*Draft for review. Screen layouts wait for the Design System and the screen mock-ups.*

### Architecture

- **Stack:** Django (Python) with SQLite locally. The database stays swappable (MariaDB later), so no SQLite-only features.
- **Front end:** server-rendered Django templates with HTMX for check-offs, inline gratitude entries, forms and filters. JavaScript only for the onboarding animation and the mascot.
- **Business logic** lives in models and services, not in views, so a mobile app or API can reuse it later.
- **One default user.** There is no login in the MVP, but all user data hangs off a `User` record, so adding authentication later is a new screen and not a data migration.

### Data model

`docs/data-model.mmd` is the source of truth, and the Django models follow it. The decisions behind it:

- Each user owns their own copy of the seven dimensions, because they can rename and remove them (R4).
- Only the identity statement and dimension descriptions are versioned (R6). Everything else is edited in place, and goals keep a status history (R9).
- Predefined habits and their evidence are global template records. Adopting one creates the user's own habit, so editing a habit never changes the evidence (R15).
- A habit log is one row per occurrence, so daily and weekly habits use the same structure (R21, R23).
- Gratitude entries are generic notes on a habit log, not tied to any goal or habit type (R22).
- Archiving applies to dimensions, goals and habits (R29).

**First setup** creates the default user, the seven dimensions, the three sample goals (R12), and the three habit templates with their evidence (R17 to R19). It is a Django data migration, so it runs once when the database is created and is not repeated on server restarts.

### Views

A journey step does not need its own view. Several steps share one.

| View | Journey steps | Requirements |
|---|---|---|
| Welcome (one message per screen) | 1 | R1, R2 |
| My vision: identity, dimensions and goals on one page. Goal details and updates open in a panel. | 2, 3, 4, 8 | R3 to R13 |
| Habits: adopt and manage. Habit details ("why it matters") open in a panel. | 5, 8 | R2, R14 to R20 |
| Today's plan (home), with the habit log reachable from each habit | 6, 7 | R21 to R26, R22 |
| Progress | 9 | R27, R28 |

### Visual design

- **Mood:** calm, warm and uncluttered, in a pink tone taken from the logo, with a warm brown ink colour and a light pastel background. Light mode only.
- **Backgrounds and buttons:** a pale pink that fades into white, and pill-shaped buttons with a gradient outline.
- **Onboarding:** one message per screen, with a text reveal and step dots on the side.
- **Imagery:** illustration and the mascot, not photos.
- **Mascot:** a minimalist character, ideally a cute strawberry, inspired by the logo. It appears on the welcome screen and in empty states, and is also the favicon and the app icon. The current logo is a placeholder that should be redrawn as a clean vector.
- **Today's plan:** super clean and minimal, with only the content that is mandatory (R24 to R26).
- **Design System:** built before the screens, with colour, type, spacing and radius tokens, and components with variants: buttons, toggles, checkboxes, inputs and cards.
- **Tagline:** "A little prep for a healthier future you". The welcome message is "Your sweet spot of all things wellbeing". Both are to be revisited with feedback.

## Success measures

*Agreed in principle. The goal progress calculation is to be confirmed.*

**What success looks like for the user:** PrepiBud helps me prepare for my day and week by showing the actions I need to take, as habits. I can easily check them off or update them, so I have clear visibility into my progress. I trust PrepiBud because the habits it proposes are personal and grounded in my life vision. It makes it easy to go through all my habits, so I grow into the person I want to become.

The founder's one-month test is the first evaluation, with week 1 as the baseline. Targets are hypotheses to adjust after the baseline.

Principles:
- Time spent in the app is not a success measure, because an easy app can take less time.
- There is no failure state for goals. A goal that is not met by its date shows how far it got.
- Progress is shown per goal and per dimension, and the headline rate always comes with the status counts next to it, so 1 achieved goal out of 3 and 1 out of 10 are not mistaken for each other.

| Type | Measure | Target | How it is measured | When |
|---|---|---|---|---|
| North star | **Goal progress rate:** the headline number of the product. Scored goals that are achieved or on track, out of all scored goals, for example 4 of 6 (67%) | At least half of the scored goals are achieved or on track, and every goal with a target has at least one update in the month | See "Goal progress, how it is calculated" | Weekly view, assessed at week 4 and then monthly |
| Leading | **Habit consistency rate:** completed must-have habit occurrences, out of those due in the week | At least 70% in weeks 2 to 4 | For each must-have habit, what was due in the calendar week (7 for a daily habit, its target for a weekly one) and what was completed, capped at the due amount. Rate = completed ÷ due, over all must-have habits. Counted by the day logged, so check-offs entered afterwards count | Each week, summarised at week 4 |
| Leading | **Staying engaged:** days with any activity | Activity on at least 5 of 7 days in weeks 2 to 4, and no gap longer than 3 days | Days with a check-off, goal update or entry, by their date | Weeks 2 to 4 |
| Guardrail | **Easy to use** | Onboarding to the first Today's plan within 30 minutes, one tap per habit check-off, and a day's plan checked off in under 1 minute | Onboarding time from the first identity version to the first check-off, from record timestamps (R30). Taps by review of the build (R21). Timing during week 1 | Week 1, then each build |

### Goal progress, how it is calculated

Each goal shows its own progress. The headline rate is the one number that summarises them, and the status counts are always shown beside it.

- **Per goal, quantity goals:** progress = (latest value − starting value) ÷ (target value − starting value). It works for goals that go down, such as 52 to 50 kg. The starting value is the one on the goal, or the first update if none is set.
- **On track:** a goal with a starting value, a target value and a target date is on track when its progress is at least the share of time elapsed, minus a tolerance of 10 percentage points. Above the elapsed share it is ahead, and below the tolerance it is behind. Behind is information and not a failure. After the target date a goal keeps its final progress, for example "75% reached".
- **Per goal, yes or no goals:** achieved counts as 100%. Otherwise only the status is shown, and the goal is not scored. Its effort is shown through the habit consistency of its linked habits.
- **Which goals are scored:** goals that are new, in progress or achieved, and that have enough data (a quantity goal with a target and a date, or an achieved goal). Behind goals stay in the count, so the rate is not inflated.
- **Headline rate:** scored goals that are achieved, on track or ahead, divided by all scored goals.
- **Shown separately, not scored:** paused, dropped and "Unsure" goals, and in-progress goals without a target.
- **Status counts:** how many goals are new, in progress, achieved, paused and dropped, per dimension and overall.

## How each constraint in the intent is met

| Constraint in the intent | How it is met |
|---|---|
| Time: about 3 days, up to 1 week | Built in the three steps of the intent. If time runs short, the animation and mascot extras are cut first, before any requirement. |
| Local responsive web app with a database, manual entry only | Django and SQLite, HTMX templates (Design), usable from 360 px (R31), persistence (R29). Default data is seeded once by a data migration (Design). |
| Room to grow: other database, cloud host | No SQLite-only features. Logic is kept in models and services (Design). |
| No authentication in the MVP | One default user, with all data linked to a `User` record (Design). |
| Evidence for every predefined habit | R17 to R19, stored as evidence records (R15). |
| Safety: general guidance, no numeric body targets, adults only | R2, with no numeric body targets in any sample goal or habit (R12, R17 to R19). |
| Privacy: only the founder's data, GDPR deferred | Data stays on the founder's computer. Legal advice is needed before friends join (Areas of concern). |
| Not in this MVP | Nothing in the requirements covers priorities among dimensions, sleep, notifications, food logging, integrations or an AI buddy. |

## Open questions from the intent

1. **Tech stack:** resolved for the MVP as Django, SQLite and HTMX (Design). Still open: how to authenticate users later, and the hosting region.
2. **Loife comparison:** still open. The founder is testing it over several days.

## Areas of concern

| Concern | Owner |
|---|---|
| Privacy and GDPR: legal advice is needed before friends or other users join, because health-related data is sensitive. | Founder, with legal advice |
| Timeline: the onboarding animation and mascot are extras. They are cut first if the build runs late. | Founder |
| The logo is important. It is a screenshot and needs a clean vector redraw before use as favicon and app icon. It is worked on separately. | Founder |
