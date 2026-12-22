import re

from django import forms
from django.utils import timezone

from bookings import phone_codes

from .models import ContactEnquiry

NAME_RE = re.compile(r"^[A-Za-z]+(?: [A-Za-z]+)*$")          # letters, single spaces between words
PHONE_RE = re.compile(r"^[0-9]{10,15}$")                     # digits only, 10–15 long
POOJA_RE = re.compile(r"^[A-Za-z][A-Za-z &()'\-]*$")         # e.g. “Ganapathi Homam”, “Lakshmi Pooja (Friday)”


def contact_words():
    """The contact form's words: admin → Website Pages → Contact Us → the form section → Small words."""
    from .models import Section
    from .section_words import defaults
    sec = Section.objects.filter(page__slug="contact", layout="contact_form").first()
    return sec.w if sec else defaults("contact_form")


class ContactForm(forms.ModelForm):
    """Enquiry form. Every field is required and checked strictly; the same rules run in the browser (static/js/main.js).
    The WhatsApp number is saved with its country code, e.g. “+1 4155550123”."""
    phone_code = forms.ChoiceField(choices=phone_codes.CHOICES, initial="IN",
                                   widget=forms.Select(attrs={"class": "js-dropdown tel-code", "autocomplete": "tel-country-code"}))
    country = forms.ChoiceField(choices=[], widget=forms.Select(attrs={"data-rule": "country", "autocomplete": "country-name"}))

    class Meta:
        model = ContactEnquiry
        fields = ["name", "phone", "email", "country", "pooja_name", "preferred_date", "message"]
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
        w = contact_words()     # admin → Website Pages → Contact Us → the form section → Small words
        self.words = w
        names = [n for _, n, _, _ in phone_codes.COUNTRIES]
        self.fields["country"].choices = [("", w["country"])] + [(n, n) for n in names] + [(w["other_country"], w["other_country"])]
        self.fields["phone_code"].widget.attrs["aria-label"] = w["phone_code"]
        self.fields["country"].widget.attrs["aria-label"] = w["country"]
        for name, field in self.fields.items():
            field.required = True
            if name != "phone_code":
                field.error_messages["required"] = w["need_" + {"pooja_name": "pooja", "preferred_date": "date"}.get(name, name)]
        attrs = lambda n: self.fields[n].widget.attrs
        attrs("name")["placeholder"] = w["name"]
        attrs("phone")["placeholder"] = w["phone"]
        attrs("email")["placeholder"] = w["email"]
        attrs("pooja_name").update(placeholder=w["pooja"], **{"aria-label": w["pooja_label"]})
        attrs("preferred_date").update(title=w["date"], **{"aria-label": w["date"]})
        attrs("message").update(placeholder=w["message"], **{"aria-label": w["message_label"]})
        self.fields["preferred_date"].widget.attrs["min"] = timezone.localdate().isoformat()

    def clean_name(self):
        value = " ".join(self.cleaned_data["name"].split())
        if not NAME_RE.match(value):
            raise forms.ValidationError("Name can contain only letters (A–Z) and spaces.")
        if len(value) < 2:
            raise forms.ValidationError("Name must be at least 2 letters.")
        return value

    def clean_phone(self):
        value = self.cleaned_data["phone"].strip().replace(" ", "")
        if not value.isdigit():
            raise forms.ValidationError("Phone number can contain only digits (0–9).")
        value = value.lstrip("0")
        if len(set(value)) == 1:
            raise forms.ValidationError("Please enter a real WhatsApp number.")
        return value

    def clean(self):
        data = super().clean()
        iso, digits = data.get("phone_code"), data.get("phone")
        if iso and digits:
            lo, hi = phone_codes.LENGTHS.get(iso, (6, 13))
            if not lo <= len(digits) <= hi:
                name, code = phone_codes.BY_ISO.get(iso, ("", ""))
                need = f"{lo}" if lo == hi else f"{lo} to {hi}"
                self.add_error("phone", self.words["bad_phone"].replace("{country}", name).replace("{code}", code)
                               .replace("{need}", need).replace("{got}", str(len(digits))))
            else:
                data["phone"] = f"{phone_codes.BY_ISO[iso][1]} {digits}"
        return data

    def save(self, commit=True):
        obj = super().save(commit=False)
        obj.phone = self.cleaned_data["phone"]
        if commit:
            obj.save()
        return obj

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


class EventNotifyForm(forms.Form):
    """Events page – “Never Miss a Sacred Event”: saved to admin → Contact Enquiries.
    Checked strictly, with the same rules in the browser (static/js/main.js, rules name / contact / country)."""
    name = forms.CharField(max_length=60, widget=forms.TextInput(attrs={
        "placeholder": "Your name", "autocomplete": "name", "maxlength": 60, "data-rule": "name"}))
    contact = forms.CharField(label="WhatsApp number or email", max_length=120, widget=forms.TextInput(attrs={
        "placeholder": "WhatsApp number (with country code) or email", "maxlength": 120, "data-rule": "contact"}))
    country = forms.ChoiceField(choices=(), error_messages={"required": "Please choose your country.", "invalid_choice": "Please choose your country from the list."}, widget=forms.Select(attrs={"data-rule": "country", "class": "js-dropdown",
                                                                         "aria-label": "Country"}))

    def __init__(self, *args, words=None, **kwargs):
        """words: the form's texts from admin → Website Pages → Events → “Never Miss a Sacred Event” (keys name, contact,
        country, other); a missing one keeps the text below."""
        from .models import Country
        super().__init__(*args, **kwargs)
        words = words or {}
        for key in ("name", "contact"):
            if words.get(key):
                self.fields[key].widget.attrs["placeholder"] = words[key]
        names = list(Country.objects.filter(is_active=True).order_by("order", "name").values_list("name", flat=True))
        if words.get("country_label"):
            self.fields["country"].widget.attrs["aria-label"] = words["country_label"]
        self.fields["country"].choices = ([("", words.get("country", "Your country"))] + [(n, n) for n in names]
                                          + [("Other", words.get("other", "Other country"))])

    def clean_name(self):
        value = " ".join(self.cleaned_data["name"].split())
        if not NAME_RE.match(value):
            raise forms.ValidationError("Name can contain only letters (A–Z) and spaces.")
        if len(value.replace(" ", "")) < 2:
            raise forms.ValidationError("Name must be at least 2 letters.")
        return value

    def clean_contact(self):
        import re
        v = self.cleaned_data["contact"].strip()
        if "@" in v:
            if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[A-Za-z]{2,}", v):
                raise forms.ValidationError("Enter a valid email address, e.g. name@example.com.")
            return v.lower()
        digits = v.replace(" ", "")
        if not re.fullmatch(r"\+?[0-9]+", digits):
            raise forms.ValidationError("Enter a WhatsApp number (digits only, + allowed at the start) or an email address.")
        if not 10 <= len(digits.lstrip("+")) <= 15:
            raise forms.ValidationError("WhatsApp number must be 10 to 15 digits, with the country code.")
        return digits

    def save(self):
        from .models import ContactEnquiry
        d = self.cleaned_data
        is_email = "@" in d["contact"]
        return ContactEnquiry.objects.create(
            name=d["name"], email=d["contact"] if is_email else "", phone="" if is_email else d["contact"],
            pooja_name="Notify me about new events",
            message=f"Please tell me when booking opens for the next online pooja event.\nCountry: {d['country']}")
