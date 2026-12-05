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

# how many digits the mobile number has (without the country code): (fewest, most)
LENGTHS = {
    "IN": (10, 10), "US": (10, 10), "CA": (10, 10), "GB": (10, 10), "AU": (9, 9), "NZ": (8, 10),
    "SG": (8, 8), "MY": (9, 10), "AE": (9, 9), "SA": (9, 9), "QA": (8, 8), "KW": (8, 8), "OM": (8, 8),
    "BH": (8, 8), "LK": (9, 9), "NP": (10, 10), "MU": (8, 8), "ZA": (9, 9), "KE": (9, 9), "DE": (10, 11),
    "FR": (9, 9), "NL": (9, 9), "CH": (9, 9), "IE": (9, 9), "IT": (9, 10), "SE": (7, 9), "NO": (8, 8),
    "DK": (8, 8), "JP": (10, 10), "HK": (8, 8), "ID": (9, 12), "TH": (9, 9), "FJ": (7, 7),
}


def length_error(iso, digits):
    """None if the number has the right length for that country, else a message for the customer."""
    lo, hi = LENGTHS.get(iso, (6, 13))
    if lo <= len(digits) <= hi:
        return None
    name, code = BY_ISO.get(iso, ("this country", ""))
    need = f"{lo}" if lo == hi else f"{lo} to {hi}"
    return f"{name} ({code}) mobile numbers have {need} digits – you entered {len(digits)}. Please check the number or the country code."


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
