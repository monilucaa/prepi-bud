from django import forms

from .models import Frequency, Habit, Priority
from .services import available_goals


class HabitForm(forms.ModelForm):
    """Create or edit a habit. The goal is optional, and "times" counts per day or per week (R14)."""

    class Meta:
        model = Habit
        fields = ["goal", "name", "description", "priority", "frequency", "times"]
        widgets = {"priority": forms.RadioSelect}

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["goal"].queryset = available_goals(user)
        self.fields["goal"].required = False
        self.fields["goal"].empty_label = "No goal"
        self.fields["goal"].label_from_instance = lambda g: g.title
        self.fields["priority"].choices = Priority.CHOICES
        self.fields["frequency"].choices = Frequency.CHOICES
        self.fields["name"].error_messages["required"] = "Please give the habit a name."
        self.fields["times"].required = False
        self.fields["description"].required = False

    def clean_times(self):
        value = self.cleaned_data.get("times")
        if value is None:
            return None  # filled in from the frequency in clean()
        if not 1 <= value <= 999:
            raise forms.ValidationError("Choose a number from 1 to 999.")
        return value

    def clean(self):
        data = super().clean()
        if data.get("times") is None and "times" not in self.errors:
            data["times"] = 1 if data.get("frequency") == Frequency.DAILY else 3
        return data

    def clean_name(self):
        return (self.cleaned_data.get("name") or "").strip()
