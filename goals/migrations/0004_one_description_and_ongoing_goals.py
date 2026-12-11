from django.db import migrations


def merge_state_text_into_description(apps, schema_editor):
    """The description now says what state the user wants to reach, so the separate
    state text is folded into it. Nothing the user typed is lost."""
    Goal = apps.get_model("goals", "Goal")
    for goal in Goal.objects.exclude(state_text=""):
        description = (goal.description or "").strip()
        state = goal.state_text.strip()
        if not description:
            goal.description = state
        elif state and state not in description:
            goal.description = f"{description}\n\n{state}"
        goal.save(update_fields=["description"])


class Migration(migrations.Migration):
    dependencies = [("goals", "0003_backfill_first_status")]
    operations = [
        migrations.RunPython(merge_state_text_into_description, migrations.RunPython.noop),
        migrations.RemoveField(model_name="goal", name="state_text"),
    ]
