# Screen designs

A reference snapshot of the approved screens, taken 2026-11-23. The live, editable designs are in the Claude Design artifact "PrepiBud screens". If the two differ, the artifact is newer, and this snapshot should be refreshed when the designs change.

`screens/` holds one `.dc.html` file per screen and `canvas.json`, which places them on the canvas. They are design prototypes, not application code: build the real screens as Django templates and use these only as the visual and behavioural reference. The mascot image in the welcome and identity screens is stored in the artifact and is not part of this snapshot. Use `static/brand/` for the real files.

## Screens and the requirements they cover

Requirement numbers refer to `intent/spec.md`.

| Screen (file) | Purpose | Requirements |
|---|---|---|
| Welcome 1 (`Main`) | First message | R1 |
| Welcome 2 (`Welcome2`) | Identity, goals, habits order, "Learn more" | R1, R2 |
| Welcome 3 (`Welcome3Open`) | Everything in one place, safety statement | R1, R2 |
| Identity (`Identity`) | Write the identity statement | R3 |
| Life vision (`Vision`) | Areas of life: describe, rename, remove, add | R4, R5, R6 |
| Goals (`Goals`) | Goals grouped by area; each opens in place with description, target, status, updates and history; pencil, trash | R7, R9, R10, R12 |
| Add a goal (`AddGoal`) | Area, name, the state you want to reach, number or state, optional target date (empty means ongoing) | R7, R8 |
| Habits (`Habits`) | Habit list, adopt, pause, resume, done, "?" evidence | R14 to R20, R28, R33 |
| Create a habit (`CreateHabit`) | Own habit linked to one goal | R14, R15 |
| Habit details (`HabitDetails`) | Edit a habit, change status | R15, R28, R33 |
| Today's plan (`Today`) | Daily habits, weekly section, gratitude, past days, "Done for today" | R21 to R25, R28, R34 |
| My vision (`MyVision`) | Identity, areas and their goals, earlier versions | R3 to R7 |
| Edit goal (`EditGoal`) | Same form as Add a goal, filled in, with Save and Cancel | R7, R8 |

The main menu (Today, My vision, Habits, Progress) is on every in-app screen and absent during setup (R32).

## Look and feel

- Font: Quicksand, self-hosted from `static/fonts/quicksand/`.
- Colours: ink `#3A1A1A`, secondary text `#6B4A4A`, primary red `#B20008` (white text), accent pink `#FF8DBD`, light pinks `#FFC3E4` and `#FFF0F7`, borders `#EADFE4`, success green `#00891F`.
- Page background fades from `#FFC3E4` at the top to white.
- Cards have radius 16 to 20 and 2px borders. Touch targets are at least 44px, with a few deliberate exceptions (the "?" icon and the Daily/Weekly toggle).
- Edit is a pencil icon, add is a + icon, remove is a trash icon. Buttons that finish an action (Save, Cancel, Add update) keep their text. One add control per screen.
- Bottom menu is 88px high. Screens are phone height and scroll inside, with the menu fixed.

## Decisions made while designing

- Habit priority is stored as must, good or nice and shown as P0, P1 and P2.
- Habit status is active, paused, done or cancelled (R33). Done can be undone.
- "Done for today" is one button for the whole day and marks the day in the week strip (R34). Each habit, including gratefulness, has its own check.
- Back returns to the screen the user came from. In the prototype this is remembered in the browser session, with a fixed fallback.
- On Life vision a description saves with Save and Cancel. There is no "Unsure" or "Skip" anywhere.
- On Habit details the goal stays a link to the goal and is not changeable there.
- The identity statement is edited on My vision only. Today links there.
- Progress is a placeholder in the menu (v2). No goal status filter in the first version (R11).

## Not designed yet

- Edit and remove for habits as actions on their screens (R15). Goals are done: each goal opens in place on the Goals screen, with pencil and trash, and edit uses `EditGoal`.
- Add, rename and remove areas of life on My vision (R4). Life vision already has it.
- Edit or remove a single gratitude entry (R22).
- Cancel for a habit (R33).
- Add a goal reached from inside the app, and Today's empty prompt (R26).
- Archive view and restore (R29), which is not in the first version.
