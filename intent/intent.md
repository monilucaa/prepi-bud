# Intent: PrepiBud MVP

Status: MVP built, in a month of use by the founder · Updated: 2026-12-16 · Owner: founder (also first user)

## Problem

At the core, every person has an identity, whether clearly defined or only vaguely understood. That identity guides a life vision, which can be described across different dimensions of life, and the vision in turn shapes our day-to-day activities and habits. Living up to the vision we set for ourselves, whether we think it through explicitly or simply go with the flow, is what adds life to our years and leads to a fulfilled life.

A strong vision depends on strong mental and physical foundations, so staying healthy is where it starts. But staying healthy over a lifetime depends on many things (movement, food, rest, mental wellbeing, relationships, work, money, how we live), and they are hard to see as one picture. Existing tools each cover a slice, are spread across apps, demand constant manual effort, and make it hard to see progress, stay consistent and stay motivated.

On top of that, many apps focus on dashboards and scores. They show people data, but they do not help them change what they do.

## Proposed outcome

A person can describe who they are and the life they want, get a short list of customisable goals and habits derived from it, including physical and mental health protocols, aiming to improve the general quality of life.

Concretely, the MVP lets the user:

1. **Define their identity, vision and goals** across all dimensions of life, so that habits can be derived from them.
2. **See where their habits come from.** Every habit they track is visibly linked to a goal, which belongs to a dimension of their vision, which rests on their identity statement.
3. **Adopt predefined habits.** Two physical-health habits and one gratefulness practice are offered, each linked to a sample goal. The must-haves are highlighted and preselected, and each habit cites the studies behind it.
4. **See this week's progress on Today, and how they are doing on a Progress screen.** Seeing progress is what keeps users motivated, so Progress is part of the MVP: habit consistency over a range the user chooses, shown by priority with a colour and a trend, colour-coded weeks and months, how each goal is moving, a weekly review, and highlights when a goal is achieved. The founder will test this over about one month.

How this works:

- **Identity, vision and goals are dated and living.** The user can update them at any time. For each goal they can log updates as they progress and set its status: new, in progress, achieved, dropped or paused.
- **Sample goals and their habits.** Two dimensions come with sample goals, each with a predefined habit:
  - Physical health and energy: *Keep or improve strength*, with the habit of strength training 3 times a week. *Nourishing your body*, with the habit of eating mostly whole foods (roughly 80% whole, minimally processed foods and 20% pleasures). How well they eat is the user's own judgment, or tracked separately by them. The app does not measure it.
  - Mental and emotional wellbeing: *Live happily and in line with your identity*, with the habit of a daily gratefulness practice (3 reasons to be grateful, kept in a diary).
- **Deactivate, not delete.** Users can deactivate any goal by setting it to paused or dropped, and bring it back later. The habits linked to a deactivated goal are no longer suggested or tracked. Users can also switch off a predefined habit on its own. Nothing is ever deleted: all history is kept for everything, including updates, status changes and check-offs. Nobody is pushed towards a goal they do not care about.
- **Habit tracking takes minimal effort**, ideally a single tap or click. There are no notifications. Users check in whenever they want, including for past days.
- **Frequency is set per habit.** The user decides whether each habit is tracked per day or per week. The defaults are weekly for strength training (3 times a week), daily for the gratefulness practice and daily for mostly whole foods, which can be switched to weekly.
- **Built and usable in three steps,** each building on the last: (1) identity, vision and goals, (2) the two physical-health habits, (3) the gratefulness practice.

Success measures will be defined in the spec.

## Users

- **First user:** the founder, an adult who wants a purposeful, healthy life and will enter all data manually.
- **Next:** a few friends, also adults, once the concept is tested.
- Assumption: no addictions or medical conditions are in scope for this MVP.

## Constraints

- **Time:** about 3 days of AI-assisted building, extendable to 1 week at most.
- **Platform and data:** responsive web app that runs locally on the founder's own computer while only they use it. Data is stored in a database so nothing the user enters is lost. Manual entry only, with no integrations with other apps or devices.
- **Room to grow:** start with a small local database, but do not lock the app in. It must be possible later to move to another database (for example MariaDB) and from the founder's computer to a cloud host.
- **No authentication in the MVP.** It is added before anyone else uses the app.
- **Evidence:** every predefined habit must reference the studies that explain why it matters.
- **Safety:** general lifestyle guidance, not medical advice. No pre-filled numeric body targets. Adults only.
- **Privacy:** only the founder's own data in this MVP, kept on their computer, so full GDPR compliance is deferred. Free text may mention other people, and the terms should say so. Before friends or other users join, legal advice is needed, because the product will launch in Europe and health-related data is sensitive.
- **Not in this MVP:** priorities among dimensions, sleep, a daily mood or wellbeing check-in, notifications, calorie or food logging, meal planning, biomarkers, tracking social connections, integrations, an AI buddy.

## Open questions

1. Tech stack: Django with SQLite is the working choice, to be confirmed in the design stage. How to authenticate users later and the eventual hosting region are still open.
2. How closely does the nearest existing app (Loife) cover this, and where does it fall short? *(Founder is testing it over several days. Not needed yet.)*