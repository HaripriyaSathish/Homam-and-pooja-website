from django import forms
from django.utils import timezone

from . import phone_codes
from .models import Booking


class CheckoutForm(forms.ModelForm):
    phone_code = forms.ChoiceField(label="Country code", choices=phone_codes.CHOICES, initial="IN")
    agree = forms.BooleanField(label="I confirm the details above are correct", required=True)

    class Meta:
        model = Booking
        fields = ["full_name", "email", "phone", "country", "city", "address", "mode", "preferred_date",
                  "gotra", "nakshatra", "rashi", "participant_names", "notes"]
        widgets = {
            "full_name": forms.TextInput(attrs={"placeholder": "Full name"}),
            "email": forms.EmailInput(attrs={"placeholder": "you@example.com"}),
            "phone": forms.TextInput(attrs={"placeholder": "Mobile number", "inputmode": "tel", "autocomplete": "tel-national"}),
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
        # country code: from the location chosen in the Locations menu (country pre-filled), else India
        if not self.is_bound:
            self.initial["phone_code"] = phone_codes.find_iso(self.initial.get("country"))
        if allowed_modes is not None:
            field = self.fields["mode"]
            field.choices = [c for c in field.choices if c[0] in allowed_modes]
            if allowed_modes:
                self.initial.setdefault("mode", field.choices[0][0])
                if len(allowed_modes) == 1:
                    field.help_text = "This service is available " + ("online only." if "online" in allowed_modes else "in person only.")

    def clean_phone(self):
        raw = (self.cleaned_data.get("phone") or "").strip()
        digits = "".join(ch for ch in raw if ch.isdigit())
        if raw.startswith("+"):          # customer typed the full number with its own code – keep it
            if not 7 <= len(digits) <= 15:
                raise forms.ValidationError("Please enter a valid phone number.")
            return "+" + digits
        digits = digits.lstrip("0")     # 098765… -> 98765…
        if not 6 <= len(digits) <= 13:
            raise forms.ValidationError("Please enter a valid phone number (digits only).")
        return digits

    def clean_preferred_date(self):
        d = self.cleaned_data.get("preferred_date")
        if d and d < timezone.localdate():
            raise forms.ValidationError("Please choose today or a future date.")
        return d

    def clean(self):
        data = super().clean()
        phone = data.get("phone")
        if phone and not phone.startswith("+"):
            iso = data.get("phone_code") or "IN"
            _, code = phone_codes.BY_ISO.get(iso, ("India", "+91"))
            problem = phone_codes.length_error(iso, phone)
            if problem:
                self.add_error("phone", problem)
            else:
                data["phone"] = f"{code} {phone}"
                self.instance.phone = data["phone"]
        if self.allowed_modes is not None and not self.allowed_modes:
            raise forms.ValidationError("Your cart has an online-only service and an in-person-only service. "
                                        "Please book them separately.")
        if data.get("mode") == "offline" and not data.get("address"):
            self.add_error("address", "Address is required for offline (in-person) service.")
        return data
