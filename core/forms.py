import re

from django import forms
from django.utils import timezone

from .models import ContactEnquiry
from core.wording import W, WL

NAME_RE = re.compile(r"^[A-Za-z]+(?: [A-Za-z]+)*$")          # letters, single spaces between words
PHONE_RE = re.compile(r"^[0-9]{10,15}$")                     # digits only, 10–15 long
POOJA_RE = re.compile(r"^[A-Za-z][A-Za-z &()'\-]*$")         # e.g. “Ganapathi Homam”, “Lakshmi Pooja (Friday)”


class ContactForm(forms.ModelForm):
    """Enquiry form. Every field is required and checked strictly; the same rules run in the browser (static/js/main.js)."""

    class Meta:
        model = ContactEnquiry
        fields = ["name", "phone", "email", "pooja_name", "preferred_date", "message"]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": WL("contact", "Name"), "maxlength": 60, "autocomplete": "name",
                                           "data-rule": "name"}),
            "phone": forms.TextInput(attrs={"placeholder": WL("contact", "Phone"), "maxlength": 15, "inputmode": "numeric",
                                            "autocomplete": "tel", "data-rule": "phone"}),
            "email": forms.EmailInput(attrs={"placeholder": WL("contact", "Email Address"), "maxlength": 120, "autocomplete": "email",
                                             "data-rule": "email"}),
            "pooja_name": forms.TextInput(attrs={"placeholder": WL("contact", "Pooja Name (e.g. Ganapathi Homam, Chandi Homam)"), "maxlength": 80,
                                                 "aria-label": "Pooja Name", "data-rule": "pooja"}),
            "preferred_date": forms.DateInput(attrs={"type": "date", "data-rule": "date", "aria-label": "Preferred Date",
                                                     "title": "Preferred Date"}, format="%Y-%m-%d"),
            "message": forms.Textarea(attrs={"placeholder": WL("contact", "Tell us which Homam or Pooja you need, and your country."), "rows": 4, "maxlength": 1000,
                                             "aria-label": "Message",
                                             "data-rule": "message"}),
        }
        error_messages = {
            "email": {"invalid": WL("contact", "Enter a valid email address, e.g. name@example.com.")},
            "preferred_date": {"invalid": WL("contact", "Choose a valid date.")},
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            field.required = True
            field.error_messages["required"] = {
                "name": "Please enter your name.", "phone": "Please enter your phone number.",
                "email": "Please enter your email address.", "pooja_name": "Please enter the pooja / homam name.",
                "preferred_date": "Please choose a preferred date.", "message": "Please type your message.",
            }[name]
        self.fields["preferred_date"].widget.attrs["min"] = timezone.localdate().isoformat()

    def clean_name(self):
        value = " ".join(self.cleaned_data["name"].split())
        if not NAME_RE.match(value):
            raise forms.ValidationError(W("contact", "Name can contain only letters (A–Z) and spaces."))
        if len(value) < 2:
            raise forms.ValidationError(W("contact", "Name must be at least 2 letters."))
        return value

    def clean_phone(self):
        value = self.cleaned_data["phone"].strip()
        if not value.isdigit():
            raise forms.ValidationError(W("contact", "Phone number can contain only digits (0–9)."))
        if not PHONE_RE.match(value):
            raise forms.ValidationError(W("contact", "Phone number must be 10 to 15 digits."))
        return value

    def clean_pooja_name(self):
        value = " ".join(self.cleaned_data["pooja_name"].split())
        if len(value) < 3 or not POOJA_RE.match(value):
            raise forms.ValidationError(W("contact", "Enter a pooja name using letters (at least 3)."))
        return value

    def clean_preferred_date(self):
        value = self.cleaned_data["preferred_date"]
        if value < timezone.localdate():
            raise forms.ValidationError(W("contact", "Preferred date cannot be in the past."))
        return value

    def clean_message(self):
        value = self.cleaned_data["message"].strip()
        if len(value) < 10:
            raise forms.ValidationError(W("contact", "Message must be at least 10 characters."))
        return value


class EventNotifyForm(forms.Form):
    """Events page – “Never Miss a Sacred Event”: saved to admin → Contact Enquiries.
    Checked strictly, with the same rules in the browser (static/js/main.js, rules name / contact / country)."""
    name = forms.CharField(max_length=60, widget=forms.TextInput(attrs={
        "placeholder": WL("events", "Your name"), "autocomplete": "name", "maxlength": 60, "data-rule": "name"}))
    contact = forms.CharField(label=WL("events", "WhatsApp number or email"), max_length=120, widget=forms.TextInput(attrs={
        "placeholder": WL("events", "WhatsApp number (with country code) or email"), "maxlength": 120, "data-rule": "contact"}))
    country = forms.ChoiceField(choices=(), error_messages={"required": WL("events", "Please choose your country."), "invalid_choice": WL("events", "Please choose your country from the list.")}, widget=forms.Select(attrs={"data-rule": "country", "class": "js-dropdown",
                                                                         "aria-label": "Country"}))

    def __init__(self, *args, **kwargs):
        from .models import Country
        super().__init__(*args, **kwargs)
        names = list(Country.objects.filter(is_active=True).order_by("order", "name").values_list("name", flat=True))
        self.fields["country"].choices = [("", "Your country")] + [(n, n) for n in names] + [("Other", "Other country")]

    def clean_name(self):
        value = " ".join(self.cleaned_data["name"].split())
        if not NAME_RE.match(value):
            raise forms.ValidationError(W("events", "Name can contain only letters (A–Z) and spaces."))
        if len(value.replace(" ", "")) < 2:
            raise forms.ValidationError(W("events", "Name must be at least 2 letters."))
        return value

    def clean_contact(self):
        import re
        v = self.cleaned_data["contact"].strip()
        if "@" in v:
            if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[A-Za-z]{2,}", v):
                raise forms.ValidationError(W("events", "Enter a valid email address, e.g. name@example.com."))
            return v.lower()
        digits = v.replace(" ", "")
        if not re.fullmatch(r"\+?[0-9]+", digits):
            raise forms.ValidationError(W("events", "Enter a WhatsApp number (digits only, + allowed at the start) or an email address."))
        if not 10 <= len(digits.lstrip("+")) <= 15:
            raise forms.ValidationError(W("events", "WhatsApp number must be 10 to 15 digits, with the country code."))
        return digits

    def save(self):
        from .models import ContactEnquiry
        d = self.cleaned_data
        is_email = "@" in d["contact"]
        return ContactEnquiry.objects.create(
            name=d["name"], email=d["contact"] if is_email else "", phone="" if is_email else d["contact"],
            pooja_name="Notify me about new events",
            message=f"Please tell me when booking opens for the next online pooja event.\nCountry: {d['country']}")
