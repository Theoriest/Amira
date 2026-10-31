"""Forms for submitting and tracking confidential tips."""

from django import forms

from .models import Tip


class TipForm(forms.ModelForm):
    """Public, no-account-required tip submission form."""

    confirm = forms.BooleanField(
        required=True,
        label="What I'm sharing is true to the best of my knowledge, and I'm happy for Amira to look into it.",
    )

    class Meta:
        model = Tip
        fields = [
            "subject", "message", "category", "urgency",
            "contact_method", "contact_detail", "attachment",
        ]
        widgets = {
            "subject": forms.TextInput(attrs={
                "placeholder": "e.g. The teenager who turned a dump site into a community garden",
                "class": "form-control",
            }),
            "message": forms.Textarea(attrs={
                "rows": 8, "class": "form-control", "data-counter": "#msgCount",
                "placeholder": "Tell it in your own words. Who's involved, what they're doing, and why it matters. "
                               "Share only the details you're comfortable with.",
            }),
            "category": forms.Select(attrs={"class": "form-control"}),
            "urgency": forms.Select(attrs={"class": "form-control"}),
            "contact_method": forms.Select(attrs={"class": "form-control", "id": "contactMethod"}),
            "contact_detail": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Only if you chose a contact method above",
            }),
            "attachment": forms.FileInput(attrs={"class": "form-control"}),
        }

    def clean(self):
        cleaned = super().clean()
        method = cleaned.get("contact_method")
        detail = (cleaned.get("contact_detail") or "").strip()
        if method and method != "none" and not detail:
            self.add_error("contact_detail", "Add the handle or address, or choose to stay anonymous.")
        if method == "none":
            cleaned["contact_detail"] = ""
        return cleaned

    def save(self, commit=True):
        tip = super().save(commit=False)
        tip.is_anonymous = self.cleaned_data.get("contact_method") == "none"
        if commit:
            tip.save()
        return tip


class TipStatusForm(forms.Form):
    """Look up a tip's status by its reference code — no account needed."""

    reference_code = forms.CharField(
        max_length=20,
        widget=forms.TextInput(attrs={
            "class": "form-control", "placeholder": "AMR-XXXX-XXXX",
            "autocomplete": "off", "spellcheck": "false",
            "style": "text-transform:uppercase;letter-spacing:.08em;",
        }),
        label="Your reference code",
    )

    def clean_reference_code(self):
        return self.cleaned_data["reference_code"].strip().upper()
