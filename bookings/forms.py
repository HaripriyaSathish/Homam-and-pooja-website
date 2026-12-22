import re
import unicodedata
from datetime import timedelta

from django import forms
from django.utils import timezone

from . import phone_codes
from .models import Booking

# The same rules are checked in the browser (templates/pages/cart/checkout.html) so customers see mistakes at once;
# these server checks are the ones that count.
NAME_PUNCT = set(" .'-")
LIST_PUNCT = set(" .'-,&/()\n\r")
EMAIL_TYPOS = {
    "gmial.com": "gmail.com", "gmai.com": "gmail.com", "gamil.com": "gmail.com", "gmail.co": "gmail.com",
    "gmail.con": "gmail.com", "gmail.cm": "gmail.com", "gmail.om": "gmail.com", "gmail.in": "gmail.com",
    "gmaill.com": "gmail.com", "gnail.com": "gmail.com", "yahoo.con": "yahoo.com", "yaho.com": "yahoo.com",
    "yahooo.com": "yahoo.com", "hotmail.con": "hotmail.com", "hotmial.com": "hotmail.com",
    "outlook.con": "outlook.com", "outlok.com": "outlook.com", "rediffmail.con": "rediffmail.com",
}
PLACEHOLDER_DOMAINS = {"example.com", "example.org", "test.com", "domain.com", "email.com", "mail.com.com"}
LINK = re.compile(r"(https?://|www\.)", re.I)


def _clean_spaces(value):
    return re.sub(r"[ \t]+", " ", (value or "").strip())


def _only(value, allowed_punct):
    """True if every character is a letter (any language, incl. Tamil/Hindi vowel signs) or allowed punctuation."""
    return all(unicodedata.category(ch)[0] in "LM" or ch in allowed_punct for ch in value)


def _letters(value):
    return sum(1 for ch in value if unicodedata.category(ch)[0] == "L")


class CheckoutForm(forms.ModelForm):
    phone_code = forms.ChoiceField(label="Country code", choices=phone_codes.CHOICES, initial="IN")
    agree = forms.BooleanField(label="I confirm the details above are correct", required=True,
                               error_messages={"required": "Please tick this box to confirm your details."})

    class Meta:
        model = Booking
        fields = ["full_name", "email", "phone", "country", "city", "address", "mode", "preferred_date",
                  "gotra", "nakshatra", "rashi", "participant_names", "notes"]
        widgets = {
            "full_name": forms.TextInput(attrs={"placeholder": "Full name", "autocomplete": "name", "maxlength": 80}),
            "email": forms.EmailInput(attrs={"placeholder": "you@example.com", "autocomplete": "email", "maxlength": 120}),
            "phone": forms.TextInput(attrs={"placeholder": "Mobile number", "inputmode": "tel", "autocomplete": "tel-national",
                                            "maxlength": 18}),
            "country": forms.TextInput(attrs={"placeholder": "Country", "autocomplete": "country-name", "maxlength": 60}),
            "city": forms.TextInput(attrs={"placeholder": "City", "autocomplete": "address-level2", "maxlength": 60}),
            "address": forms.Textarea(attrs={"rows": 2, "placeholder": "Address (needed for offline / in-person)",
                                             "autocomplete": "street-address", "maxlength": 500}),
            "preferred_date": forms.DateInput(attrs={"type": "date"}),
            "gotra": forms.TextInput(attrs={"placeholder": "Gotram (optional)", "maxlength": 40}),
            "nakshatra": forms.TextInput(attrs={"placeholder": "Nakshatram (optional)", "maxlength": 40}),
            "rashi": forms.TextInput(attrs={"placeholder": "Rasi (optional)", "maxlength": 40}),
            "participant_names": forms.Textarea(attrs={"rows": 2, "placeholder": "Names to include in sankalpam", "maxlength": 500}),
            "notes": forms.Textarea(attrs={"rows": 3, "placeholder": "Any special instructions", "maxlength": 1000}),
        }
        error_messages = {
            "full_name": {"required": "Please enter your name."},
            "email": {"required": "Please enter your email address.",
                      "invalid": "Please enter a valid email address, e.g. name@gmail.com."},
            "phone": {"required": "Please enter your mobile number."},
            "country": {"required": "Please enter your country."},
        }

    def __init__(self, *args, allowed_modes=None, words=None, **kwargs):
        """allowed_modes: the modes every service in the cart offers (admin → Services → Online / Offline switches).
        words: {key: (label, hint)} from admin → Website Pages → Cart → “Checkout – Devotee Details form”."""
        super().__init__(*args, **kwargs)
        words = words or {}
        for name, field in self.fields.items():
            label, hint = words.get(name, ("", ""))
            if label:
                field.label = label
            if hint and "placeholder" in field.widget.attrs:
                field.widget.attrs["placeholder"] = hint
        mode = self.fields["mode"]
        mode.choices = [(k, words.get(k, ("", ""))[0] or v) for k, v in mode.choices]
        self.allowed_modes = allowed_modes
        self.fields["country"].required = True
        today = timezone.localdate()
        self.fields["preferred_date"].widget.attrs.update(min=today.isoformat(), max=(today + timedelta(days=365)).isoformat())
        # country code: from the location chosen in the Locations menu (country pre-filled), else India
        if not self.is_bound:
            self.initial["phone_code"] = phone_codes.find_iso(self.initial.get("country"))
        if allowed_modes is not None:
            field = self.fields["mode"]
            field.choices = [c for c in field.choices if c[0] in allowed_modes]
            if allowed_modes:
                self.initial.setdefault("mode", field.choices[0][0])
                if len(allowed_modes) == 1:
                    key = "online_only" if "online" in allowed_modes else "in_person_only"
                    field.help_text = words.get(key, ("", ""))[0] or ("This service is available " + (
                        "online only." if "online" in allowed_modes else "in person only."))

    # ---- single fields
    def clean_full_name(self):
        name = _clean_spaces(self.cleaned_data.get("full_name"))
        if not _only(name, NAME_PUNCT):
            raise forms.ValidationError("Name can have letters, spaces, dots and hyphens only – no numbers or symbols.")
        if _letters(name) < 2 or len(name) > 80:
            raise forms.ValidationError("Please enter your full name (2 to 80 letters).")
        return name

    def clean_email(self):
        email = (self.cleaned_data.get("email") or "").strip().lower()
        domain = email.rsplit("@", 1)[-1]
        if domain in EMAIL_TYPOS:
            raise forms.ValidationError(f"Did you mean {email.rsplit('@', 1)[0]}@{EMAIL_TYPOS[domain]}? "
                                        "Please check the email address.")
        if domain in PLACEHOLDER_DOMAINS:
            raise forms.ValidationError("Please enter your own email address – your booking confirmation is sent there.")
        return email

    def clean_phone(self):
        raw = (self.cleaned_data.get("phone") or "").strip()
        if re.search(r"[^\d\s()+-]", raw) or "+" in raw[1:]:
            raise forms.ValidationError("Phone number can have digits only.")
        digits = "".join(ch for ch in raw if ch.isdigit())
        if digits and len(set(digits)) == 1:          # 0000000000, 9999999999 …
            raise forms.ValidationError("Please enter a real mobile number.")
        if raw.startswith("+"):          # customer typed the full number with its own code – keep it
            if not 7 <= len(digits) <= 15:
                raise forms.ValidationError("Please enter a valid phone number.")
            return "+" + digits
        digits = digits.lstrip("0")     # 098765… -> 98765…
        if not 6 <= len(digits) <= 13:
            raise forms.ValidationError("Please enter a valid phone number (digits only).")
        return digits

    def _place(self, field, label):
        value = _clean_spaces(self.cleaned_data.get(field))
        if value and (not _only(value, NAME_PUNCT | set(",()")) or _letters(value) < 2):
            raise forms.ValidationError(f"Please enter a valid {label} (letters only).")
        return value

    def clean_country(self):
        return self._place("country", "country")

    def clean_city(self):
        return self._place("city", "city")

    def clean_address(self):
        address = (self.cleaned_data.get("address") or "").strip()
        if address:
            if len(address) < 10 or _letters(address) < 5:
                raise forms.ValidationError("Please enter the full address – door number, street and area.")
            if LINK.search(address):
                raise forms.ValidationError("Please remove the web link from the address.")
        return address

    def _optional_word(self, field, label):
        value = _clean_spaces(self.cleaned_data.get(field))
        if value and not _only(value, NAME_PUNCT | {"/", ","}):
            raise forms.ValidationError(f"{label} can have letters only.")
        return value

    def clean_gotra(self):
        return self._optional_word("gotra", "Gotram")

    def clean_nakshatra(self):
        return self._optional_word("nakshatra", "Nakshatram")

    def clean_rashi(self):
        return self._optional_word("rashi", "Rasi")

    def clean_participant_names(self):
        names = (self.cleaned_data.get("participant_names") or "").strip()
        if names and not _only(names, LIST_PUNCT):
            raise forms.ValidationError("Names can have letters only – separate them with commas or new lines.")
        return names

    def clean_notes(self):
        notes = (self.cleaned_data.get("notes") or "").strip()
        if LINK.search(notes):
            raise forms.ValidationError("Please remove web links from the instructions.")
        return notes

    def clean_preferred_date(self):
        d = self.cleaned_data.get("preferred_date")
        today = timezone.localdate()
        if d and d < today:
            raise forms.ValidationError("Please choose today or a future date.")
        if d and d > today + timedelta(days=365):
            raise forms.ValidationError("Please choose a date within the next 12 months.")
        return d

    # ---- whole form
    def clean(self):
        data = super().clean()
        phone = data.get("phone")
        if phone and not phone.startswith("+"):
            iso = data.get("phone_code") or "IN"
            _, code = phone_codes.BY_ISO.get(iso, ("India", "+91"))
            problem = phone_codes.length_error(iso, phone)
            if not problem and iso == "IN" and phone[0] not in "6789":
                problem = "Indian mobile numbers start with 6, 7, 8 or 9. Please check the number."
            if problem:
                self.add_error("phone", problem)
            else:
                data["phone"] = f"{code} {phone}"
                self.instance.phone = data["phone"]
        if self.allowed_modes is not None and not self.allowed_modes:
            raise forms.ValidationError("Your cart has an online-only service and an in-person-only service. "
                                        "Please book them separately.")
        if data.get("mode") == "offline":
            if not data.get("address") and "address" not in self.errors:
                self.add_error("address", "Address is required for offline (in-person) service.")
            if not data.get("city") and "city" not in self.errors:
                self.add_error("city", "City is required for offline (in-person) service.")
        return data
