from django.db import migrations, models


def daily_habits_once_a_day(apps, schema_editor):
    """Until now the number meant "times a week". A daily habit is once a day."""
    Habit = apps.get_model("habits", "Habit")
    Habit.objects.filter(frequency="daily").update(times=1)


class Migration(migrations.Migration):
    dependencies = [("habits", "0002_predefined_habits")]
    operations = [
        migrations.RenameField("habit", "times_per_week", "times"),
        migrations.AlterField("habit", "times", models.PositiveSmallIntegerField(default=1, help_text="Target number of times per day or per week.")),
        migrations.RunPython(daily_habits_once_a_day, migrations.RunPython.noop),
    ]
