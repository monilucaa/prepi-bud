# Spec: PrepiBud MVP

From: `intent/intent.md` (founder). Status: MVP, agreed and built. Requirements, journey and designs are in line with each other. Screens live in the design files, and this spec only holds what they must do.
Skills applied: `product-management:write-spec`.

## User journey

*Rewritten around the user's jobs to be done, for review. Each bullet is something the user can do, so each one is a test case. R-numbers point to the requirements that define the detail.*

**Job 1. Set up: "As a user, I want to set up my account, with my identity and my vision for each area of my life."** *(first visit, no menu)*

- See a short welcome with three messages, an expandable "Learn more" that states PrepiBud gives general lifestyle guidance, not medical advice, and no video slot until a video exists (R1, R2).
- Write an identity statement in one or two sentences, with an example shown (R3).
- Read what a life vision is, then go through the areas of life. Seven are suggested. Rename or remove any of them, add your own, and describe your best life in the ones you care about. Under each area, with your description in view, add the goals that bring you toward it, by name only. Leave the rest blank, or skip the whole step for now (R4, R5, R7).
- Go back to the previous step at any point, and continue to habits. Finishing setup is recorded, so the welcome is not shown again and the main menu appears (R1, R32).

**Job 2. Goals: "As a user, I want to see, add, edit and remove the goals in my vision."**

- See the three sample goals that already exist under their areas, on the vision screen in setup and in My vision afterwards (R12).
- Add a goal under an area by typing its name. It starts as a "state" with no description, so one line is enough (R7, R8).
- Open a goal on its own screen to add a description, numbers and a target date, change its status, log updates and see its history (R7, R8).
- On a goal's screen: a description of the state you want to reach, and how you will know, either by a number (unit, optional starting value and target value) or by that state alone. A target date is optional, and with none the goal is ongoing. It starts as "new" (R7, R8).
- Edit a goal, or remove it (archived, not deleted) (R7, R29).
- Change a goal's status to new, in progress, achieved, paused or dropped, and see the dated history of status changes (R9).
- Log an update on a goal at any time, with a note and, for a measurable goal, an optional current value. Updates and status changes appear together in the goal's history (R10).
- A paused, dropped or removed goal takes its habits out of Today's plan, and reactivating it brings them back (R13).
- Filtering goals by status is not in the first version (R11).

**Job 3. Habits: "As a user, I want to see, add, edit and remove the habits that make me the person I want to be, linked to a goal when that helps."**

- See the habits list: each habit with its goal (when it has one), priority (P0, P1 or P2), frequency and status (R14, R33).
- Adopt the three predefined habits (strength training, mostly whole foods, gratefulness), which are linked to the sample goals. Each card shows its recommended priority, and you adopt the ones that fit (R16 to R19).
- Tap "?" on a habit to see why it matters, with the evidence and its limits (R17 to R19).
- Create your own habit with a name, optional description, an optional goal, priority, frequency (per day or per week) and how many times. Predefined and custom habits look and behave the same (R14, R15, R20).
- Open a habit to edit any of those details, or remove it (R15).
- Change a habit's status: pause and resume, mark done and undo, or cancel. Each change is dated and the history stays (R33).
- Move from a habit to its goal (if any) and your identity, and from a goal to its habits (R28).

**Job 4. Daily: "As a user, I want to see my habits for today so I can record my progress."**

- Open Today's plan and see a compact identity statement (collapsed, with a way to edit it), the daily habits as cards that show their goal, and the weekly habits in a collapsed "This week" section with a one-line summary such as "Strength: 1 of 3" (R24, R23).
- Check a habit off with one tap and undo it with a second tap. A habit you do several times a day, or more than seven times a week (such as 30 different plants a week), is counted with + and − instead (R21).
- On the gratefulness card, add reasons one at a time, see the count (for example "1 of 3"), and tap "Done" when finished, with any number of entries (R22).
- See a weekly habit's progress build up as you check it off, counted per calendar week starting Monday (R23).
- Pick an earlier day from the week strip to check off habits or add and change gratitude entries for it. Future days cannot be marked (R21, R22).
- Close the day with "Done for today", which marks that day in the week strip, and reopen it if needed (R34).
- See this week's progress and a clearly labelled, non-clickable "coming soon" strip (R25).
- With no habits adopted, see a prompt to adopt or create one (R26).

**Job 5. Progress: "As a user, I want to see how consistent I am with my habits and how my goals are moving, so I stay motivated."**

- Open Progress from the main menu and choose the time range once at the top (1 week, 4 weeks, 12 weeks or all), which applies to the habits and the goals (R35).
- See a short review of the week that just ended, on Sunday and Monday, which can be closed (R43).
- See the current week as 7 colour-coded days, always with the numbers beside the colours, and the week against last week (R36, R40).
- Open the monthly overview, collapsed by default, to see a colour-coded month with each week's total, and move to earlier months (R40).
- See positive highlights in one list: a celebration when a goal is achieved, milestones as they are reached, the best week and the next milestone (R36, R41, R42).
- See the habits, most important first, each with its consistency for the chosen range, and expand one in place to see its days and its log (R27, R38).
- See the goals by area of life with a progress bar, how far each moved in the chosen range, and the summary of achieved or on-track goals (R37).
- With nothing recorded yet, see a friendly empty state that points to Today or Habits (R39).

**Throughout the app**

- After setup, a main menu with Today, My vision, Habits and Progress is on every screen. My vision is where the identity, the areas of life and their goals are viewed and edited. Progress shows how consistent the user is and how the goals are moving (R32, R27).
- Every edit to the identity statement or an area's description keeps an earlier dated version that can be viewed, and changes nothing else (R6).
- Everything is saved, and works at 360 px and at desktop width (R29 to R31).
- *Not in the MVP:* charts of goal values over time, goal priorities, and filtering goals by status (R11).

## Requirements

*Agreed. R-numbers are stable, so later sections can refer to them.*

### Welcome and safety

- **R1.** First launch shows the welcome screen with the three messages and an expandable "Learn more" section. The video slot is not shown until a video exists. The app records when the user completes onboarding. The welcome is not shown again after that, and the main menu (R32) appears from then on.
- **R2.** The welcome "Learn more" section states that PrepiBud gives general lifestyle guidance, not medical advice.

### Identity and vision

- **R3.** The user can create and edit one identity statement of free text, with an example shown on the empty state.
- **R4.** The life vision starts with seven pre-filled dimensions: Physical health and energy, Mental and emotional wellbeing, Relationships and community, Career and finances, Learning and growth, Hobbies, play and joy, and Lifestyle. The user can rename or remove them and add their own.
- **R5.** Each dimension's description is optional, and the user can leave any dimension blank. A description is written in the dimension itself and only changes when the user taps Save. Cancel discards what was typed since the last save. The approved explanation of what a life vision is appears before the dimensions and can be reopened from the vision page. The whole vision step can be skipped during setup and filled in later.
- **R6.** Every edit to the identity statement or a dimension's description saves a new dated version. The user can see earlier versions: under the identity statement, and under each area's description, an "Earlier versions" control opens a list of the previous versions, newest first, each with its date. The current text is not repeated in the list, a version that was left blank is not listed, a date shows its year only when it is not this year, and with no earlier version it says "No earlier versions yet." An edit does not change goals or any other item.

### Goals

- **R7.** A goal belongs to one dimension. The user can create, view, edit and remove (archive) goals. Goals are added and listed under their area of life on the vision screen, where the area's description stays in view. Adding needs only a name, and the goal gets its own screen for the details, status, updates and history.
- **R8.** A goal has a description that says what state the user wants to reach, and the description is optional. The user says how they will know: a number or a state. A number goal has a unit, and optionally a starting value and a target value. A goal added by name only is a state goal with no description. Any goal has an optional target date, and a goal without one is ongoing, meaning the user wants to keep doing it. For example, losing weight from 52 to 50 kg has a starting value of 52, and "feel calm and rested" is a state.
- **R9.** A goal has one status: new, in progress, achieved, dropped or paused. A new goal starts as "new". The user can change the status at any time, and each change is saved with its date.
- **R10.** The user can add an update to any goal at any time. An update has a date, a note and, for a measurable goal, an optional current value.
- **R11.** *(v2, not in the first version.)* The goals list can be filtered by status. The default view shows ongoing goals (new and in progress), and achieved goals can be viewed separately.
- **R12.** On first setup, three sample goals exist: *Keep or improve strength* and *Nourishing your body* under Physical health and energy, and *Live happily and in line with your identity* under Mental and emotional wellbeing. They can be edited, paused, dropped or removed like any other goal.
- **R13.** When a goal is paused, dropped or removed, its habits no longer appear in Today's plan. Reactivating the goal brings them back. All history stays.

### Habits

- **R14.** A habit has a name, an optional description, an optional linked goal (a habit does not need a goal), a priority (must-have, good-to-have or nice-to-have), a frequency (per day or per week) and a target number of times in that period, for example 2 times a day or 30 times a week. A habit that is done once a day is "Every day". The suggested starting targets are 3 for strength training, 5 for mostly whole foods and 3 for gratefulness.
- **R15.** Predefined habits and their evidence are stored as records in the database, not hardcoded in the application. The user can create, view, edit and remove (archive) habits, and can pause and resume any habit (R33). Predefined and custom habits look and behave identically.
- **R16.** Each predefined habit comes with a recommended priority, which the user can change. Each habit card shows its priority, and the user adopts the habits that fit with one tap each. For a custom habit, the user selects the priority.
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
- **R33.** A habit has one status: active, paused, done or cancelled. Adopting a predefined habit or creating a custom one starts it as active. Paused, done and cancelled habits do not appear in Today's plan. Paused means "not now" and can be resumed. Done means the user has finished with the habit, and the user can undo it. Cancelled means the user stopped the habit without finishing it. Each status change is saved with its date, and the history stays. A predefined habit that is not adopted has no record yet. Status is separate from archiving (R29), which removes a habit from view.
- **R20.** The three predefined habits share the same card and the same detail view: name, linked goal, frequency, "why it matters" and check-off. The only difference is the gratefulness entry field (R22).

### Check-in

- **R21.** One tap or click marks a habit done for a day, and a second tap undoes it. A habit with a target above one a day, or above seven a week, is counted instead, with + and − buttons, and counts as done for the day when the day's count reaches its daily target. The user can mark any past day, and cannot mark a future day. "Today" is the device's local date. A habit ticked once a day also has a second button, "not met" (a cross), for the days the user says no, for example when the calorie and protein needs were not met. It is different from not answering, it replaces a tick (and a tick replaces it), and a second press takes it back. It counts as not achieved everywhere, with no other effect. Counted, weekly and written (gratefulness) habits do not have it.
- **R22.** **Gratefulness entries.**
  - Given the gratefulness card on Today's plan, when the user types a reason and confirms, then the entry is saved immediately with its date, and the card shows the count (for example "1 of 3").
  - Given any number of entries for a day, including none, when the user taps "Done", then the habit is marked done for that day. Three entries is the suggestion, not a requirement, and the user can still add more entries.
  - The user can add, edit and remove entries for any past day, and view all entries in the habit log, by date. The habit log shows the entries of any habit, and is not specific to gratitude.
- **R23.** A weekly habit counts completions per calendar week and shows progress such as "1 of 3". Weeks start on Monday.

### Home and progress

- **R24.** Today's plan shows a compact identity statement at the top on web, then the daily habits as cards, each showing its goal when it has one. Weekly habits sit in a collapsed "This week" section whose header summarises their progress.
- **R25.** Today's plan has a small view of this week's progress and a clearly labelled "coming soon" strip. No control in it is clickable until the feature exists.
- **R26.** When the user has no habits adopted, Today's plan shows a prompt to adopt or create a habit.
- **R34.** Today's plan has one "Done for today" button, separate from the habit check-offs (it does not tick any habit, and ticking every habit does not press it). Pressing it closes that day, and a second press reopens it. A closed day is marked in the week strip on Today only, not on Progress. The same button reads "Done for the day" on a past day. Each closing is saved with its date.
- **R27.** **Habit consistency.** Progress lists the user's active, paused and done habits, most important first (P0, then P1, then P2; the priority itself is not shown on this screen). Each card shows the share of its target reached over the chosen range (R35), for example "92% in 4 weeks". The percentage is green from 80%, amber from 50% and red below that, and an arrow shows how it changed from the previous period of the same length (up, down or no change, for example "\u25b2 12%"). There is no arrow for all time or when the habit did not exist in the previous period. A line under the heading explains the colours and the arrow. The week by week detail is inside the card. Expanding a habit, in place, shows its target and the count for the chosen range, one calendar week day by day, with the weekday and the date on each day and arrows to move to earlier weeks (and back to this one), and its log when it has one (R38). A habit counts from the day it was adopted, only days up to today are counted, and cancelled or removed habits are not listed but their history is kept.
- **R35.** **Time range.** At the top of Progress the user chooses one range for the whole screen: 1 week, 4 weeks (the default), 12 weeks or all time. It applies to the habits (R27), the goals (R37) and the highlights (R36, R42). The current week and its review (R36, R43) are always this week, and the monthly overview (R40) has its own month arrows. The choice is kept in the page address, so going back to the page keeps it.
- **R36.** **This week and highlights.** Progress shows the current week's consistency next to last week's ("up 10 points" or "same as last week"; when it is lower, only "last week was 80%", never framed as a loss). One compact **Highlights** list holds the goal-achieved card (R41), the best week so far, the milestones (R42), newest first, and the next milestone as its last row. Highlights state only what happened, are hidden when there is nothing positive to say, and no streak is shown.
- **R37.** **Goal progress.** Progress shows the goals by area of life, in the order of the life vision, as there is no goal priority. A goal with a number shows a progress bar and a line such as "50% · 2 to 5 km, now 3.5 km · up 25 points in 4 weeks · on track", calculated as in "Goal progress, how it is calculated": the movement follows the chosen range (R35), and the "ahead", "on track" or "behind" label shows when the goal has a target date. Behind is information, not failure. A full bar means achieved, and the status is not repeated as a label. A goal without a number shows its latest update, and a paused or dropped goal shows its status. At the top of the goals there is the summary of the success measures: scored goals achieved or on track, out of all scored goals, with the status counts always next to it. Expanding a goal, in place, shows its updates in date order.
- **R38.** **Habit log.** A habit has a log only when the user wrote something to it, which today is the reasons for the gratefulness habit, newest first with their dates, in a list that scrolls when there are many. A habit that is only ticked has no log, because the week shows it all. The reasons are edited or removed on Today (R22), not on Progress.
- **R39.** **Empty state.** With no habits adopted, or nothing recorded yet, Progress shows a friendly message and a link to Today or to Habits, and no empty calendars.
- **R40.** **Colour-coded weeks and months.** Progress shows the current week as 7 days, and a monthly overview, collapsed by default, as a calendar with one square per day, and the user can move to earlier months (back to the first month with a habit, and not past this month). A day's colour comes from the share of the daily habits due that day that were achieved: no habit due is plain, none achieved is the lightest, then partly, mostly and all achieved in growing strength, and a future day is dashed. Each week row of the month also shows the week's consistency, which is the success measure (completed over due, capped at the due amount, over all habits). Colour is never the only signal: every square carries its number ("4/5") and an accessible label, and the colours differ in lightness. The user can tap an earlier day to open it on Today.
- **R41.** **Goal achieved highlight.** When a goal is achieved, it is highlighted on Progress with a celebration card at the top of the goals (the goal, its area, the date it was achieved and the days it took), shown for 4 weeks after the date and kept in the goal's history. The same moment is marked in the month calendar on the day.
- **R42.** **Milestones.** Milestones appear in the Highlights list (R36), newest first, followed by the next one in reach. Habit milestones are the 10th, 25th, 50th and 100th completion of a habit, and the first week in which all its target was met. Goal milestones are a measurable goal passing 25%, 50% and 75%, and a goal being achieved (R41). A milestone states what happened and when, never what was missed, and each is shown once. The next milestone shows the count so far ("22 of 25").
- **R43.** **Weekly review.** On the last day of the week (Sunday) and the day after, Progress shows a "Your week in review" card at the top: the number of check-offs, the habit that went best and one kind line, chosen by how the week went. An empty week shows an invitation instead of a review, and the words never speak of failure. The user can close it, which closes it for that week only, and the next Sunday brings the next one. The figures of earlier weeks stay in the monthly overview (R40).
- **R44.** *Dropped from the MVP after reviewing the design: the identity "votes" and the mascot message at the top of Progress took too much space for what they gave. They can come back in a later version.*
- **R28.** From any habit the user can reach its goal (when it has one), the goal's dimension. The identity statement is one tap away in My vision on the main menu. From any goal the user can reach its habits.

### Navigation

- **R32.** After onboarding, a main menu with Today, My vision, Habits and Progress is available on every screen. My vision shows the life vision. Progress shows the user's progress (R27, R35 to R39). The menu is not shown during onboarding.

### Data and platform

- **R29.** All entries persist in the database across restarts. Removing an item archives it: it is hidden and its history is kept. Viewing and restoring removed items is not in the first version.
- **R30.** Every record stores when it was created and last changed.
- **R31.** Every journey step is usable at a phone-width browser (360 px) and at desktop width.

## Design

*Draft for review. Screens and visual design live in the design files (the "PrepiBud screens" board, to be saved into `docs/design/`), not in this spec.*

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
- Habit status and its history are stored like goal status (R33), and the completion of onboarding is recorded on the user (R1).

**First setup** creates the default user, the seven dimensions, the three sample goals (R12), and the three habit templates with their evidence (R17 to R19). It is a Django data migration, so it runs once when the database is created and is not repeated on server restarts.

### Screens

The screens, their layout and the journey between them are defined in the design files. This spec only states what they must do (the requirements above). Every journey step is usable at phone width and at desktop width (R31).

### Brand

- **Mood:** calm, warm and uncluttered, in the pink of the logo, in light mode only.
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

*Progress shows these calculations (R37).*

Each goal shows its own progress. The headline rate is the one number that summarises them, and the status counts are always shown beside it.

- **Per goal, quantity goals:** progress = (latest value − starting value) ÷ (target value − starting value). It works for goals that go down, such as 52 to 50 kg. The starting value is the one on the goal, or the first update if none is set.
- **On track:** a goal with a starting value, a target value and a target date is on track when its progress is at least the share of time elapsed, minus a tolerance of 10 percentage points. Above the elapsed share it is ahead, and below the tolerance it is behind. Behind is information and not a failure. After the target date a goal keeps its final progress, for example "75% reached".
- **Per goal, yes or no goals:** achieved counts as 100%. Otherwise only the status is shown, and the goal is not scored. Its effort is shown through the habit consistency of its linked habits.
- **Which goals are scored:** goals that are new, in progress or achieved, and that have enough data (a quantity goal with a target and a date, or an achieved goal). Behind goals stay in the count, so the rate is not inflated.
- **Headline rate:** scored goals that are achieved, on track or ahead, divided by all scored goals.
- **Shown separately, not scored:** paused and dropped goals, and in-progress goals without a target.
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
