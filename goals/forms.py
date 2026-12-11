from django import forms

from vision.services import active_dimensions

from .models import Goal
from .services import create_goal


class GoalForm(forms.ModelForm):
    """Add or edit a goal. A number goal needs a unit; a state goal needs nothing more (R7, R8)."""

    class Meta:
        model = Goal
        fields = [
            "dimension", "title", "description", "kind", "unit",
            "start_value", "target_value", "target_date",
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
        if data.get("kind") == Goal.MEASURABLE:
            if not (data.get("unit") or "").strip():
                self.add_error("unit", "Please say what you measure, for example kg.")
        else:
            data["unit"] = ""
            data["start_value"] = data["target_value"] = None
        return data

    def save(self, commit=True):
        """A new goal also records its first status change (R9)."""
        if self.instance.pk or not commit:
            return super().save(commit=commit)
        fields = {name: self.cleaned_data[name] for name in self._meta.fields}
        return create_goal(**fields)
