"""Country calling codes for the checkout phone field.

Each entry: (ISO code, country name, dialling code, other names people type in the Country box).
The checkout picks the code from the location chosen in the Locations menu, or from what the
customer types in "Country"; the customer can always change it.
"""

COUNTRIES = [
    ("IN", "India", "+91", ["bharat", "ind"]),
    ("US", "USA", "+1", ["united states", "united states of america", "us", "america", "u.s.a", "u.s."]),
    ("CA", "Canada", "+1", []),
    ("GB", "United Kingdom", "+44", ["uk", "u.k.", "england", "britain", "great britain", "scotland", "wales"]),
    ("AU", "Australia", "+61", []),
    ("NZ", "New Zealand", "+64", []),
    ("SG", "Singapore", "+65", []),
    ("MY", "Malaysia", "+60", []),
    ("AE", "UAE", "+971", ["united arab emirates", "dubai", "abu dhabi", "sharjah"]),
    ("SA", "Saudi Arabia", "+966", ["ksa"]),
    ("QA", "Qatar", "+974", []),
    ("KW", "Kuwait", "+965", []),
    ("OM", "Oman", "+968", []),
    ("BH", "Bahrain", "+973", []),
    ("LK", "Sri Lanka", "+94", []),
    ("NP", "Nepal", "+977", []),
    ("MU", "Mauritius", "+230", []),
    ("ZA", "South Africa", "+27", []),
    ("KE", "Kenya", "+254", []),
    ("DE", "Germany", "+49", []),
    ("FR", "France", "+33", []),
    ("NL", "Netherlands", "+31", ["holland"]),
    ("CH", "Switzerland", "+41", []),
    ("IE", "Ireland", "+353", []),
    ("IT", "Italy", "+39", []),
    ("SE", "Sweden", "+46", []),
    ("NO", "Norway", "+47", []),
    ("DK", "Denmark", "+45", []),
    ("JP", "Japan", "+81", []),
    ("HK", "Hong Kong", "+852", []),
    ("ID", "Indonesia", "+62", []),
    ("TH", "Thailand", "+66", []),
    ("FJ", "Fiji", "+679", []),
]

BY_ISO = {iso: (name, code) for iso, name, code, _ in COUNTRIES}

CHOICES = [(iso, f"{code}  {name}") for iso, name, code, _ in COUNTRIES]   # code first: it stays visible in the narrow box


def find_iso(country_text, default="IN"):
    """'United States' / 'usa' / 'Dubai' -> 'US' / 'US' / 'AE'."""
    t = (country_text or "").strip().lower().rstrip(".")
    if not t:
        return default
    for iso, name, _, aliases in COUNTRIES:
        if t == name.lower() or t == iso.lower() or t in aliases:
            return iso
    return default


def js_lookup():
    """{typed name: iso} for the checkout page script."""
    out = {}
    for iso, name, _, aliases in COUNTRIES:
        for n in [name, *aliases]:
            out[n.lower()] = iso
    return out
