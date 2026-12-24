"""Exchange rates for the currency switcher. Prices are stored in ₹; the browser converts them.

Rates are fetched from a free public API (no key, no visitor data sent) and cached for 6 hours.
If that fails, the rates typed in admin → Website Settings are used."""
import json
import logging
from urllib.request import Request, urlopen

from django.core.cache import cache

log = logging.getLogger(__name__)

CURRENCIES = [  # code, symbol, label
    ("INR", "₹", "Indian Rupee"),
    ("USD", "$", "US Dollar"),
    ("GBP", "£", "British Pound"),
    ("SGD", "S$", "Singapore Dollar"),
    ("AUD", "A$", "Australian Dollar"),
    ("CAD", "C$", "Canadian Dollar"),
    ("AED", "Dh ", "UAE Dirham"),
    ("MYR", "RM ", "Malaysian Ringgit"),
]
RATES_URL = "https://open.er-api.com/v6/latest/INR"
CACHE_KEY = "fx_rates_inr_v2"


def _fetch():
    req = Request(RATES_URL, headers={"User-Agent": "website-currency-switcher"})
    with urlopen(req, timeout=3) as r:
        data = json.loads(r.read().decode("utf-8"))
    rates = data.get("rates") or {}
    out = {}
    for code, _, _ in CURRENCIES[1:]:
        per_inr = float(rates[code])          # 1 ₹ = x USD
        if per_inr <= 0:
            raise ValueError(code)
        out[code] = per_inr
    return out


def get_rates(site):
    """{"INR": 1, "USD": 0.0113, …} – value of 1 ₹ in each currency."""
    fallback = {"INR": 1.0, "USD": 1 / float(site.rate_usd or 88), "GBP": 1 / float(site.rate_gbp or 117),
                "SGD": 1 / float(site.rate_sgd or 68), "AUD": 1 / float(site.rate_aud or 60),
                "CAD": 1 / float(site.rate_cad or 65), "AED": 1 / float(site.rate_aed or 25),
                "MYR": 1 / float(site.rate_myr or 22)}
    if not site.currency_auto_rates:
        return fallback
    cached = cache.get(CACHE_KEY)
    if cached is None:
        try:
            cached = {"INR": 1.0, **_fetch()}
            cache.set(CACHE_KEY, cached, 6 * 3600)
        except Exception as exc:  # network down, API changed … → admin rates, try again in an hour
            log.warning("Exchange rates not updated: %s", exc)
            cached = {}
            cache.set(CACHE_KEY, cached, 3600)
    return cached or fallback


def currency_config(site):
    return {
        "auto_pick": site.currency_auto_pick,
        "rates": get_rates(site),
        "currencies": [{"code": c, "symbol": s, "label": l} for c, s, l in CURRENCIES],
    }
