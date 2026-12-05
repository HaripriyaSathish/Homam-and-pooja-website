"""
Automatic Tamil / Hindi script for mantra verses.

Mantras are written in English letters in the admin (for example "Om Shivaya Namaha" or
"oṁ namō varāhavadanāyai namaḥ |"). The same verse is produced in Tamil and Hindi (Devanagari)
script so devotees can chant in the script they read.

* Text with diacritics (ā, ī, ṁ, ḥ, ś …) is converted offline with indic_transliteration (ISO 15919).
* Plain English spelling is sent to Google Input Tools transliteration, which understands loose
  spellings; if the internet is not available, an offline best-effort conversion is used instead.
"""
import json
import logging
import re
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

from indic_transliteration import sanscript

log = logging.getLogger(__name__)

LANGS = {"tamil": ("ta", sanscript.TAMIL), "hindi": ("hi", sanscript.DEVANAGARI)}
_DIACRITICS = re.compile(r"[āīūṛṝḷēōṁṃḥṅñṭḍṇśṣĀĪŪṚĒŌṀṂḤṄÑṬḌṆŚṢ]")


def _offline(line, script, scheme):
    text = line
    if scheme == sanscript.ISO:
        # "oṁ" at the start of a word is the sacred syllable Om (long o)
        text = re.sub(r"(?i)\boṁ", "ōṁ", text)
    else:
        text = text.lower()
    out = sanscript.transliterate(text, scheme, script)
    if script == sanscript.DEVANAGARI:
        out = out.replace("ओं", "ॐ").replace("ओम्", "ॐ").replace("ऒम्", "ॐ").replace(" |", " ।")
    else:
        out = out.replace("ஒம்", "ஓம்")
    return out


def _google(line, lang_code):
    query = urllib.parse.urlencode({"text": line, "itc": f"{lang_code}-t-i0-und", "num": 1,
                                    "cp": 0, "cs": 1, "ie": "utf-8", "oe": "utf-8"})
    with urllib.request.urlopen("https://inputtools.google.com/request?" + query, timeout=8) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if data[0] != "SUCCESS":
        raise ValueError("transliteration failed")
    return data[1][0][1][0]


def _line(line, lang):
    code, script = LANGS[lang]
    if not line.strip():
        return ""
    if _DIACRITICS.search(line):
        return _offline(line, script, sanscript.ISO)
    try:
        return _google(line, code)
    except Exception as exc:  # no internet / service changed -> offline fallback
        log.info("Online transliteration unavailable (%s); using offline conversion.", exc)
        return _offline(line, script, sanscript.OPTITRANS)


def transliterate(text, lang):
    """Return `text` (one verse per line) in Tamil ('tamil') or Hindi ('hindi') script."""
    lines = (text or "").splitlines()
    if not lines:
        return ""
    with ThreadPoolExecutor(max_workers=8) as pool:
        return "\n".join(pool.map(lambda ln: _line(ln, lang), lines))
