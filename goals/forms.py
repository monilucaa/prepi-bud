from django import forms

from vision.services import active_dimensions

from .models import Goal
from .services import create_goal


class GoalForm(forms.ModelForm):
    """Add or edit a goal. A number needs a unit, a state needs a description (R7, R8)."""

    class Meta:
        model = Goal
        fields = [
            "dimension", "title", "description", "kind", "unit",
            "start_value", "target_value", "target_date", "state_text",
        ]
        widgets = {"target_date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d")}

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["dimension"].queryset = active_dimensions(user)
        self.fields["dimension"].empty_label = None
        self.fields["dimension"].label_from_instance = lambda d: d.name
        self.fields["title"].error_messages["required"] = "Please give the goal a name."
        self.fields["dimension"].error_messages["required"] = "Please choose an area of life."

    def clean(self):
        data = super().clean()
        kind = data.get("kind")
        if kind == Goal.MEASURABLE:
            if not (data.get("unit") or "").strip():
                self.add_error("unit", "Please say what you measure, for example kg.")
            data["state_text"] = ""
        elif kind == Goal.STATE:
            if not (data.get("state_text") or "").strip():
                self.add_error("state_text", "Please describe the state you want to reach.")
            data["unit"] = ""
            data["start_value"] = data["target_value"] = data["target_date"] = None
        return data

    def save(self, commit=True):
        """A new goal also records its first status change (R9)."""
        if self.instance.pk or not commit:
            return super().save(commit=commit)
        fields = {name: self.cleaned_data[name] for name in self._meta.fields}
        return create_goal(**fields)
