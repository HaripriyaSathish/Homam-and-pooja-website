"""Standard texts for the service pages, used when a service has nothing of its own in admin
(“Ritual details” / “What is included”). Edit a service in admin to give it its own list."""

STANDARD_INCLUDES = [
    "Sankalpam in your name, gotram and nakshatram",
    "Pooja items (Pooja Samagri)",
    "Pandit Dakshina",
    "Vedic Pandits – the number you choose in the package",
    "Zoom / Google Meet link to take part live (for online bookings)",
]

RITUAL_STEPS = {
    "homam": [
        "Ganapathi Pooja – prayer to Lord Ganesha to remove obstacles",
        "Sankalpam – the vow taken in your name, gotram and nakshatram",
        "Kalasa Sthapanam and Avahanam – invoking the deity",
        "Agni Pratishtapanam – lighting the sacred fire",
        "Main Homam – the {deity} mantras chanted with offerings (ahuti) into the fire",
        "Poornahuti – the final full offering",
        "Aarti and blessings",
    ],
    "japam": [
        "Ganapathi Pooja – prayer to Lord Ganesha to remove obstacles",
        "Sankalpam – the vow taken in your name, gotram and nakshatram",
        "Avahanam – invoking the deity",
        "{deity} – the mantra japam / parayanam chanted by the Pandits for the set count",
        "Aarti and blessings",
    ],
    "pooja": [
        "Ganapathi Pooja – prayer to Lord Ganesha to remove obstacles",
        "Sankalpam – the vow taken in your name, gotram and nakshatram",
        "Avahanam and the main Pooja with traditional offerings",
        "Archana – chanting the names of the deity",
        "Naivedyam and Aarti",
        "Blessings",
    ],
}

def online_steps(request=None):
    """[(icon, title, text)] for “How Online Participation Works” on every service page –
    admin → Website Pages → Service page → Words & labels."""
    from core.wording import W_list
    return [tuple(r) for r in W_list("service-page", "\n".join(" | ".join(r) for r in ONLINE_STEPS), cols=3, request=request)]


ONLINE_STEPS = [
    ("shopping_cart", "Book", "Choose the number of Pandits and book online, or message us on WhatsApp."),
    ("edit_note", "Share Sankalpam details", "Send the names, gotram, nakshatram and rasi for the Sankalpam."),
    ("event_available", "Get the date & Zoom / Meet link", "We confirm the date and time in IST and your local time, and send the Zoom or Google Meet link."),
    ("smart_display", "Join live", "Join on Zoom or Google Meet from your phone or computer and take part in the Sankalpam from home, anywhere in the world."),
]


# ---------------------------------------------------------------------------
# Ceremony-specific steps. First matching keyword (in the service name, lower case) wins.
# A service's own “Ritual details” in admin always comes first.
CEREMONY_STEPS = [
    (("kumbabhishekam",), [
        "Anugnai and Ganapathi Pooja – seeking permission and blessings to begin",
        "Vastu Shanthi and Pravesa Bali – purifying the temple premises",
        "Mritsangrahanam and Ankurarpanam – collecting sacred earth and sowing the navadhanya",
        "Yagasala Pooja – kalasams installed and worshipped over several kalams (sessions)",
        "Ashtabandhanam – fixing the deity on the peetam",
        "Maha Poornahuti – the final offering in the yagasala",
        "Kalasa procession and Kumbabhishekam – the sacred kalasa water poured over the vimanam and the deity",
        "Maha Deeparadhana and Prasadam",
    ]),
    (("prana pradishtai", "prana pratishta"), [
        "Ganapathi Pooja and Sankalpam",
        "Jaladhivasam and Dhanyadhivasam – the idol rests in water and grain",
        "Homam for the deity being installed",
        "Netronmeelanam – opening of the eyes",
        "Prana Pratishta – invoking life into the idol with Vedic mantras",
        "Abhishekam, Alankaram and Maha Deeparadhana",
    ]),
    (("griha pravesam", "gruhapravesam", "griha pravesh"), [
        "Ganapathi Pooja – prayer to Lord Ganesha to remove obstacles",
        "Punyahavachanam – purifying the new home with sacred water",
        "Sankalpam in the family's names, gotram and nakshatram",
        "Vastu Pooja and Vastu Shanthi Homam",
        "Navagraha Homam and Lakshmi Pooja",
        "Gho Pooja (where possible) and entering the home with the kalasam",
        "Boiling milk in the new kitchen (Paal Kaichal), Aarti and blessings",
    ]),
    (("vivaha", "wedding"), [
        "Ganapathi Pooja and Sankalpam",
        "Punyahavachanam and Nandi Shraddham – blessings of the elders and ancestors",
        "Kashi Yatra and Maalai Maatral (as per family tradition)",
        "Kanyadanam – the bride given in marriage",
        "Mangalya Dharanam – tying the thali",
        "Panigrahanam and Saptapadi – the seven sacred steps",
        "Vivaha Homam, Ammi Midithal and Arundhati Darshanam",
        "Aashirvadam – blessings for the couple",
    ]),
    (("namakaranam", "naming ceremony"), [
        "Ganapathi Pooja – prayer to Lord Ganesha",
        "Punyahavachanam – purification with sacred water",
        "Sankalpam for the child and family",
        "Naming – the chosen name whispered in the child's right ear and written on rice",
        "Ayush Sooktam chanting for the child's long life",
        "Aarti and blessings",
    ]),
    (("shashti abda", "sathabhishekam", "bhimaratha", "ugra ratha", "ugraratha"), [
        "Ganapathi Pooja and Sankalpam for the couple",
        "Punyahavachanam and Kalasa Sthapanam",
        "Ayush Homam, Mrityunjaya Homam and Navagraha Homam",
        "Poornahuti",
        "Kalasa Abhishekam – the couple bathed with the sanctified kalasa water",
        "Mangalya Dharanam – renewal of the marriage vows",
        "Aashirvadam – blessings from the elders and priests",
    ]),
    (("satyanarayana",), [
        "Ganapathi Pooja and Sankalpam",
        "Kalasa Sthapanam and Navagraha Pooja",
        "Satyanarayana Pooja with Archana",
        "Satyanarayana Katha – the five chapters read aloud",
        "Naivedyam of Sheera (Prasadam)",
        "Aarti and blessings",
    ]),
    (("mandala pooja",), [
        "Day 1 – Ganapathi Pooja and Sankalpam in your name, gotram and nakshatram",
        "Daily pooja, archana and naivedyam for 48 days",
        "Updates and photos shared during the Mandalam",
        "Day 48 – special pooja, Poornahuti and Maha Deeparadhana",
    ]),
    (("navaratri",), [
        "Day 1 – Ganapathi Pooja, Sankalpam and Kalasa Sthapanam",
        "Daily pooja, archana and parayanam for the nine days",
        "Final day – Homam, Poornahuti and Aarti",
    ]),
    (("daily pooja",), [
        "Sankalpam on the first day in your name, gotram and nakshatram",
        "Daily abhishekam, archana and naivedyam",
        "Aarti every day for the period you book",
    ]),
    (("pitru", "daan"), [
        "Ganapathi Pooja and Sankalpam with the ancestors' names and gotram",
        "Tarpanam – offering of water and sesame to the ancestors",
        "Daan – the offerings given in their name",
        "Prayers for the peace of the ancestors",
    ]),
]

# Duration shown on the service page when the service has none in admin.
CEREMONY_DURATIONS = [
    (("kumbabhishekam",), "1–3 days (depends on the temple and the rituals)"),
    (("prana pradishtai", "prana pratishta"), "About half a day"),
    (("maha rudra", "ati rudra"), "1 day or more (depends on the number of Pandits)"),
    (("vivaha", "wedding"), "About 3–4 hours"),
    (("shashti abda", "sathabhishekam", "bhimaratha", "ugra ratha"), "About 4–5 hours"),
    (("mandala pooja",), "48 days"),
    (("navaratri",), "9 days"),
    (("daily pooja",), "About 30 minutes a day"),
    (("namakaranam", "naming ceremony"), "About 1–1½ hours"),
    (("pitru", "daan"), "About 1–2 hours"),
    (("satyanarayana",), "About 2 hours"),
]
STANDARD_DURATION = {
    "homam": "About 2–3 hours",
    "japam": "About 1½–3 hours (depends on the japam count)",
    "pooja": "About 1½–2 hours",
}

# Pooja materials (samagri). The standard list for the kind, plus a line for the deity.
STANDARD_SAMAGRI = {
    "homam": [
        "Pure cow's ghee",
        "Samidh – sacred wood sticks for the fire",
        "Homa dravyas – rice, sesame and navadhanya (nine grains)",
        "Kalasam with silk cloth and mango leaves",
        "Flowers and garlands",
        "Fruits, coconut, betel leaves and nuts",
        "Turmeric, kumkum and sandalwood",
        "Camphor, incense and lamps",
    ],
    "japam": [
        "Kalasam with silk cloth and mango leaves",
        "Flowers and garlands",
        "Fruits, coconut, betel leaves and nuts",
        "Turmeric, kumkum and sandalwood",
        "Camphor, incense and lamps",
        "Naivedyam (food offering)",
    ],
    "pooja": [
        "Kalasam with silk cloth and mango leaves",
        "Flowers and garlands",
        "Fruits, coconut, betel leaves and nuts",
        "Turmeric, kumkum and sandalwood",
        "Camphor, incense and lamps",
        "Naivedyam (food offering)",
    ],
}
TEMPLE_SAMAGRI = [
    "Yagasala materials – kalasams, homa kundams and homa dravyas",
    "Sacred waters for the kalasams",
    "Navaratnas and metals for the peetam",
    "Ashtabandhanam",
    "Silk cloths, flowers and garlands",
    "The full list is shared with the temple committee when the dates are fixed",
]
DEITY_SAMAGRI = [
    (("baglamukhi",), "Yellow flowers, turmeric and yellow cloth for Goddess Baglamukhi"),
    (("pratyangira",), "Dried red chillies offered into the fire, as is traditional for this Homam"),
    (("thila",), "Black sesame (thila) for the offerings"),
    (("navagraha", "surya", "chandra", "angaraka", "chevvai", "budha", "guru", "shukra", "shani", "rahu", "ketu"),
     "Navadhanya and the nine kinds of samidh, one for each planet"),
    (("mrityunjaya", "ayush"), "Durva grass, amrita (giloy) twigs and sesame for long life"),
    (("dhanvantari",), "Medicinal herbs offered into the fire"),
    (("ganapat", "ganesh", "ganapathy"), "Modakam, arugampul (durva grass) and sugarcane for Lord Ganesha"),
    (("lakshmi", "kubera", "kanakadhara", "sri sukta", "bhagya"), "Lotus flowers and yellow silk for Goddess Lakshmi"),
    (("durga", "chandi", "varahi", "lalitha", "tripura", "baglamukhi", "matangi", "mahavidya", "parvathi"),
     "Red flowers and red silk cloth for the Goddess"),
    (("shiva", "rudra", "pashupatha", "nandhi", "bhairava", "uma maheshwara", "veerabhadra"), "Bilva leaves and vibhuti for Lord Shiva"),
    (("sudarshana", "narasimha", "narayana", "vishnu", "varaha", "purusha"), "Tulasi leaves for Lord Vishnu"),
    (("saraswathi", "hayagriva", "hayagreeva", "dakshinamoorthy", "education"), "White flowers, and books and pens placed for blessing"),
    (("subramanya", "shatru samhara"), "Red flowers and panchamirtham for Lord Murugan"),
    (("anjaneya",), "Betel-leaf garland and butter for Lord Hanuman"),
    (("vastu", "bhoo"), "Sacred earth and navadhanya for the Vastu offering"),
]


def match(name, table):
    """First value in a [(keywords, value)] table whose keyword appears in the name."""
    name = name.lower()
    for keys, value in table:
        if any(k in name for k in keys):
            return value
    return None
