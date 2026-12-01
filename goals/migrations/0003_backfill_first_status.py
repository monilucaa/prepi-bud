from django.db import migrations


def add_first_status(apps, schema_editor):
    """Goals made before status history existed get their first dated status record (R9)."""
    Goal = apps.get_model("goals", "Goal")
    Change = apps.get_model("goals", "GoalStatusChange")
    for goal in Goal.objects.filter(status_changes__isnull=True):
        change = Change.objects.create(goal=goal, status=goal.status)
        # Keep the goal's own creation time, so the history date is right.
        Change.objects.filter(pk=change.pk).update(created_at=goal.created_at)


class Migration(migrations.Migration):
    dependencies = [("goals", "0002_goalstatuschange_goalupdate")]
    operations = [migrations.RunPython(add_first_status, migrations.RunPython.noop)]
