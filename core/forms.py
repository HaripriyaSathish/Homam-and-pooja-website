import re

from django import forms
from django.utils import timezone

from .models import ContactEnquiry

NAME_RE = re.compile(r"^[A-Za-z]+(?: [A-Za-z]+)*$")          # letters, single spaces between words
PHONE_RE = re.compile(r"^[0-9]{10,15}$")                     # digits only, 10–15 long
POOJA_RE = re.compile(r"^[A-Za-z][A-Za-z &()'\-]*$")         # e.g. “Ganapathi Homam”, “Lakshmi Pooja (Friday)”


class ContactForm(forms.ModelForm):
    """Enquiry form. Every field is required and checked strictly; the same rules run in the browser (static/js/main.js)."""

    class Meta:
        model = ContactEnquiry
        fields = ["name", "phone", "email", "pooja_name", "preferred_date", "message"]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Name", "maxlength": 60, "autocomplete": "name",
                                           "data-rule": "name"}),
            "phone": forms.TextInput(attrs={"placeholder": "Phone", "maxlength": 15, "inputmode": "numeric",
                                            "autocomplete": "tel", "data-rule": "phone"}),
            "email": forms.EmailInput(attrs={"placeholder": "Email Address", "maxlength": 120, "autocomplete": "email",
                                             "data-rule": "email"}),
            "pooja_name": forms.TextInput(attrs={"placeholder": "Pooja Name (e.g. Ganapathi Homam, Chandi Homam)", "maxlength": 80,
                                                 "aria-label": "Pooja Name", "data-rule": "pooja"}),
            "preferred_date": forms.DateInput(attrs={"type": "date", "data-rule": "date", "aria-label": "Preferred Date",
                                                     "title": "Preferred Date"}, format="%Y-%m-%d"),
            "message": forms.Textarea(attrs={"placeholder": "Tell us which Homam or Pooja you need, and your country.", "rows": 4, "maxlength": 1000,
                                             "aria-label": "Message",
                                             "data-rule": "message"}),
        }
        error_messages = {
            "email": {"invalid": "Enter a valid email address, e.g. name@example.com."},
            "preferred_date": {"invalid": "Choose a valid date."},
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
            raise forms.ValidationError("Name can contain only letters (A–Z) and spaces.")
        if len(value) < 2:
            raise forms.ValidationError("Name must be at least 2 letters.")
        return value

    def clean_phone(self):
        value = self.cleaned_data["phone"].strip()
        if not value.isdigit():
            raise forms.ValidationError("Phone number can contain only digits (0–9).")
        if not PHONE_RE.match(value):
            raise forms.ValidationError("Phone number must be 10 to 15 digits.")
        return value

    def clean_pooja_name(self):
        value = " ".join(self.cleaned_data["pooja_name"].split())
        if len(value) < 3 or not POOJA_RE.match(value):
            raise forms.ValidationError("Enter a pooja name using letters (at least 3).")
        return value

    def clean_preferred_date(self):
        value = self.cleaned_data["preferred_date"]
        if value < timezone.localdate():
            raise forms.ValidationError("Preferred date cannot be in the past.")
        return value

    def clean_message(self):
        value = self.cleaned_data["message"].strip()
        if len(value) < 10:
            raise forms.ValidationError("Message must be at least 10 characters.")
        return value
