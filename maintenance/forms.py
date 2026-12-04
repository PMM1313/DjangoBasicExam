
from django import forms
from django.contrib.auth.models import User

from .models import RepairRecord


class RepairRecordForm(forms.ModelForm):

    class Meta:
        model = RepairRecord

        fields = [
            "equipment",
            "assigned_technicians",
            "problem_description",
            "repair_notes",
            "status",
            "date_completed",
            "repair_cost",
        ]

        widgets = {
            "equipment": forms.Select(),

            "assigned_technicians": forms.SelectMultiple(
                attrs={"class": "form-select"}
            ),

            "problem_description": forms.Textarea(
                attrs={
                    "rows": 4,
                    "placeholder": "Describe the equipment problem",
                }
            ),

            "repair_notes": forms.Textarea(
                attrs={
                    "rows": 4,
                    "placeholder": "Describe the repair work performed",
                }
            ),

            "status": forms.Select(),

            "date_completed": forms.DateInput(
                attrs={"type": "date"},
                format="%Y-%m-%d",
            ),

            "repair_cost": forms.NumberInput(
                attrs={"min": 0, "step": "0.01"}
            ),
        }

        labels = {
            "assigned_technicians": "Assigned technicians",
        }

        help_texts = {
            "assigned_technicians": "Select one or more technicians.",
            "status": "Choose reported, in progress, or completed.",
            "date_completed": "Enter the completion date when the repair is completed.",
            "repair_cost": "Enter the repair cost.",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["date_completed"].input_formats = ["%Y-%m-%d"]

        self.fields["assigned_technicians"].queryset = User.objects.filter(
            groups__name="Technicians",
            is_active=True,
        ).distinct().order_by("username")
