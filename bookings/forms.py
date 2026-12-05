from django import forms
from django.utils import timezone

from .models import Booking


class CheckoutForm(forms.ModelForm):
    agree = forms.BooleanField(label="I confirm the details above are correct", required=True)

    class Meta:
        model = Booking
        fields = ["full_name", "email", "phone", "country", "city", "address", "mode", "preferred_date",
                  "gotra", "nakshatra", "rashi", "participant_names", "notes"]
        widgets = {
            "full_name": forms.TextInput(attrs={"placeholder": "Full name"}),
            "email": forms.EmailInput(attrs={"placeholder": "you@example.com"}),
            "phone": forms.TextInput(attrs={"placeholder": "+91 98xxxxxxx"}),
            "country": forms.TextInput(attrs={"placeholder": "Country"}),
            "city": forms.TextInput(attrs={"placeholder": "City"}),
            "address": forms.Textarea(attrs={"rows": 2, "placeholder": "Address (needed for offline / in-person)"}),
            "preferred_date": forms.DateInput(attrs={"type": "date"}),
            "gotra": forms.TextInput(attrs={"placeholder": "Gotram (optional)"}),
            "nakshatra": forms.TextInput(attrs={"placeholder": "Nakshatram (optional)"}),
            "rashi": forms.TextInput(attrs={"placeholder": "Rasi (optional)"}),
            "participant_names": forms.Textarea(attrs={"rows": 2, "placeholder": "Names to include in sankalpam"}),
            "notes": forms.Textarea(attrs={"rows": 3, "placeholder": "Any special instructions"}),
        }

    def __init__(self, *args, allowed_modes=None, **kwargs):
        """allowed_modes: the modes every service in the cart offers (admin → Services → Online / Offline switches)."""
        super().__init__(*args, **kwargs)
        self.allowed_modes = allowed_modes
        if allowed_modes is not None:
            field = self.fields["mode"]
            field.choices = [c for c in field.choices if c[0] in allowed_modes]
            if allowed_modes:
                self.initial.setdefault("mode", field.choices[0][0])
                if len(allowed_modes) == 1:
                    field.help_text = "This service is available " + ("online only." if "online" in allowed_modes else "in person only.")

    def clean_preferred_date(self):
        d = self.cleaned_data.get("preferred_date")
        if d and d < timezone.localdate():
            raise forms.ValidationError("Please choose today or a future date.")
        return d

    def clean(self):
        data = super().clean()
        if self.allowed_modes is not None and not self.allowed_modes:
            raise forms.ValidationError("Your cart has an online-only service and an in-person-only service. "
                                        "Please book them separately.")
        if data.get("mode") == "offline" and not data.get("address"):
            self.add_error("address", "Address is required for offline (in-person) service.")
        return data
