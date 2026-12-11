from django import forms

from .models import Frequency, Habit, Priority
from .services import available_goals


class HabitForm(forms.ModelForm):
    """Create or edit a habit. The goal is optional (R14)."""

    class Meta:
        model = Habit
        fields = ["goal", "name", "description", "priority", "frequency", "times_per_week"]
        widgets = {"priority": forms.RadioSelect, "frequency": forms.RadioSelect}

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["goal"].queryset = available_goals(user)
        self.fields["goal"].required = False
        self.fields["goal"].empty_label = "No goal"
        self.fields["goal"].label_from_instance = lambda g: g.title
        self.fields["priority"].choices = Priority.CHOICES
        self.fields["frequency"].choices = Frequency.CHOICES
        self.fields["name"].error_messages["required"] = "Please give the habit a name."
        self.fields["times_per_week"].required = False
        self.fields["description"].required = False

    def clean_times_per_week(self):
        value = self.cleaned_data.get("times_per_week")
        if value is None:
            return self.instance.times_per_week or 3
        if not 1 <= value <= 7:
            raise forms.ValidationError("Choose between 1 and 7 times a week.")
        return value

    def clean_name(self):
        return (self.cleaned_data.get("name") or "").strip()
