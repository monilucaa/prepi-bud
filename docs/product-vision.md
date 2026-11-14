# Intent 00: Product vision (PrepiBud)

Status: DRAFT v2 for review · Date: 2026-11-13 · Owner: founder (also first user)

> Background only. Where this differs from `intent/intent.md`, the intent wins.

> "PrepiBud" is a working title. A similarly named app (Preppi AI, meal planner) exists, so check trademark and app-store availability before launch.

## 1. Problem

At the core, every person has an identity, whether clearly defined or only vaguely understood. That identity guides a life vision, which can be described across different dimensions of life, and the vision in turn shapes our day-to-day activities and habits. Living up to the vision we set for ourselves, whether we think it through explicitly or simply go with the flow, is what adds life to our years and leads to a fulfilled life.

A strong vision depends on strong mental and physical foundations, so staying healthy is where it starts. But staying healthy over a lifetime depends on many things (movement, food, rest, mental wellbeing, relationships, work, money, how we live), and they are hard to see as one picture. Existing tools each cover a slice, are spread across apps, demand constant manual effort, and make it hard to see progress, stay consistent and stay motivated.

On top of that, many apps focus on dashboards and scores. They show people data, but they do not help them change what they do.

## 2. Product statement

**A friendly planner for your whole-life routine, including physical and mental health, grounded in your identity.**

PrepiBud preps you for a better future self. It is a buddy that helps you decide who you want to be, translates that into a small number of goals and habits, and helps you keep them. It does not try to solve everything, and where useful it can work alongside other apps.

## 3. Who it is for

- Health-aware adults who want to add life to their years, not only years to their life. Adults only.
- Assumption: no addictions or medical conditions in scope for early versions.
- Adoption path: the founder first, then a few friends.

## 4. Desired outcome

A person can describe who they are and the life they want, get a short list of customisable goals and habits derived from it, including physical and mental health protocols, aiming to improve the general quality of life.

Success measures will be defined together once scope is stable (see open questions).

## 5. Core model

### 5.1 Identity statement (sits above everything)
One or two sentences in the user's own words describing who they are: what defines them and what brings them joy. For example: "I'm a surfing, remote-working, creative person who loves the beach and styling." It is not a dimension. It frames and tailors everything below. Purpose is deliberately not a separate field.

### 5.2 Life vision: dimensions
**In-app explanation (draft copy, to refine):**
> Your life vision is what you imagine for yourself in the future, perhaps a year from now, or more or less. It helps guide your decisions, behaviours and habits, and shapes the person you want to be. Imagine your best possible life, with everything you would ever wish for. This vision already exists, whether you think it through or just live by it. Having it upfront helps you guide yourself more clearly, aligning your conscious actions with your unconscious, intrinsic desires. Your vision can evolve, so feel free to update it whenever you want.

Then the dimensions. All are optional. Defaults are pre-filled so onboarding is easy, and users can rename, remove or add their own.

1. Physical health and energy
2. Mental and emotional wellbeing
3. Relationships and community
4. Career and finances
5. Learning and growth
6. Hobbies, play and joy
7. Lifestyle

### 5.3 Goals
- A goal belongs to a dimension and is written by the user. The app does not pre-fill goals. Making goals actionable (habits, protocols) is a later step.
- Goals can be **measurable** (a number and a date) or a **state** (for example "my relationships with close friends are strong"). Only measurable goals need a metric. PrepiBud does not try to measure relationship quality.
- Any goal or detail can be marked **undecided**. Uncertainty is allowed.

### 5.4 Goal tracking and review
- Goals, their status and their updates are persisted throughout the user's journey.
- Status: **ongoing** (for example "Improve my surfing") or **achieved and closed** (for example "Finish business school").
- Users can add an update to any goal at any time, and can view goals by status.
- The vision as a whole has **one review date**, default yearly and configurable, rather than per-goal reminders, to avoid noise.

### 5.5 Habits and protocols
- Users can see or define their habits, set how often each occurs, and check them off as they happen. Example fitness protocol: running 2x a week, legs 1x, glutes 1x, upper body 2x.
- Habits follow the principles popularised by *Atomic Habits*: start from identity ("the kind of person who..."), make habits obvious, attractive, easy and satisfying, keep them tiny at first, and never miss twice.
- Each habit or protocol item is tagged **must-have**, **good-to-have** or **nice-to-have**, so plans can be tailored to personal needs and time.
- **Predefined must-have protocols reference the studies behind them**, explaining why they matter. Public health guidelines come first. Popular personalities such as Huberman are inspiration only, not authority. Users can **disable** any predefined protocol, even a must-have.
- Design principle: **longevity that adds life to years.** Protocols are tailored to what people want to do with their years. For example, someone who wants to surf daily needs mobility, shoulder strength and cardio.

## 6. MVP scope

Only the MVP is defined for now. Later phases will be defined once the MVP is learned from.

The MVP contains:
1. Account and persistent storage, so nothing is lost between sessions.
2. Identity statement.
3. Life vision with the in-app explanation and dimensions with pre-filled defaults.
4. Goals with measurable or state types, an undecided flag, status (ongoing or achieved), and updates added at any time. One review date for the whole vision.
5. Habits and protocols: users can see, define, set frequency for and check off habits.
6. **Two pre-populated fitness protocols** with study references, which the user can disable. *(To be defined together, after the identity and vision scope is settled.)*
7. **Gratefulness practice:** a daily activity, not a protocol. Each day the user adds 3 reasons to be grateful (more if they want), kept in a diary that persists.

First user: the founder, entering data manually. No integrations.

**Parked for later (not scheduled):** priorities (for example marking at most 3 dimensions as top priorities, to be added on demand), sleep influencing training, daily "one small thing I did as my best self" check-in, journaling, nutrition and meal planning, calorie-tracker link, biomarkers and lab results, optional wearable data, preventive care, dietary restrictions, injuries and medical conditions, measurements such as height and weight to track progress (to be introduced with more fitness protocols), AI buddy guidance, mobile app.

## 7. Out of scope (for now)

- Tracking or measuring social connections, or building a social network.
- Substance use and addiction support.
- Lab results and biomarker tracking.
- Third-party integrations (wearables, Apple Health, calorie apps).
- Sleep tracking and daily check-ins.
- Detailed fat-loss or body-composition goals (users write their own goals; we decide later how to make them actionable).

## 8. Constraints

- **Time:** target about 3 days of AI-assisted building, extendable to 1 week if needed. Keep it minimal and build on a coherent foundation, not a feature factory. If scope has to shrink, reduce protocol content before touching the vision, goals and habit core (to be agreed).
- **Persistence:** a backend and database are required from the start so data is not lost. No integrations.
- **Privacy (MVP):** only the founder's own data, so full GDPR compliance is deferred. Free text, including the gratitude diary, may contain personal data about other people. The app should state this in its terms. Before friends or other users join, get legal advice, because terms alone are unlikely to be enough under GDPR.
- **Privacy (before others use it):** the product will launch in Europe. Health-related data is sensitive, so plan for explicit consent, separate consent for any AI reading user content, data minimization, export and delete, and EU hosting.
- **Platform:** responsive web app first. Native mobile is likely needed long term (for example for Apple Health), so the decision is deferred until scope is clear.

## 9. Safety stance

- The app gives general lifestyle guidance, not medical advice, and says so.
- It does not pre-fill or encourage extreme or numeric body targets, and it avoids pushing restriction or rapid weight loss. Language around food and body goals stays careful, and users are pointed to professionals where appropriate.
- When more fitness protocols are added, users may be asked for measurements such as height and weight to track their evolution.
- Adult users only.

## 10. Existing solutions and differentiation

Checked on 2026-11-13 from App Store listings and web search. Listings only, not hands-on testing.

- **Identity-based habit apps** (Become, Shift): identity leads to habits, but without a life vision, dimensions or health protocols.
- **Life-design and coaching apps** (AlignU, Loife, Remente, LifeWheel): values or identity, a vision, goals, habits, wheel-of-life dimensions and journaling, in some cases with gratitude and an AI coach. These are the closest to the chain "identity to vision to goals to habits".
- **Longevity apps** (Longevity One, Vora, Humanity and others): scores and health protocols, but without an identity or vision layer.

What we did not find: an app that grounds **evidence-referenced, tiered, disable-able physical and mental health protocols** in a user's own identity and life vision. The differentiation is the combination, and it is narrower than it first looked. It should be validated by trying the closest apps before building (see open questions).

## 11. Open questions

1. The two default fitness protocols, with study references. *(Founder to propose, after identity and vision scope is settled.)*
2. Goal status beyond ongoing and achieved, for example paused or dropped.
3. "Tick off regularly" per habit: which frequency options (daily, X times a week, specific days)?
4. Success measures for the MVP and later.
5. Tech stack, authentication approach and hosting region.
6. Default content for each dimension, the onboarding flow and final copy.
7. Hands-on test of the closest existing apps (AlignU, Loife, Remente) to confirm the differentiation.
8. Final name, and trademark and store checks.
9. Wording of terms and consent for sharing with friends.