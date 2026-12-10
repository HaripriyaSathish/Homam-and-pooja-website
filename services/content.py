"""Standard texts for the service pages, used when a service has nothing of its own in admin
(“Ritual details” / “What is included”). Edit a service in admin to give it its own list."""

STANDARD_INCLUDES = [
    "Sankalpam in your name, gotram and nakshatram",
    "Pooja items (Pooja Samagri)",
    "Pandit Dakshina",
    "Vedic Pandits – the number you choose in the package",
    "Live video link to take part online (for online bookings)",
]

RITUAL_STEPS = {
    "homam": [
        "Ganapathi Pooja – prayer to Lord Ganesha to remove obstacles",
        "Sankalpam – the vow taken in your name, gotram and nakshatram",
        "Kalasa Sthapanam and Avahanam – invoking the deity",
        "Agni Pratishtapanam – lighting the sacred fire",
        "Main Homam – the deity's mantras chanted with offerings (ahuti) into the fire",
        "Poornahuti – the final full offering",
        "Aarti and blessings",
    ],
    "japam": [
        "Ganapathi Pooja – prayer to Lord Ganesha to remove obstacles",
        "Sankalpam – the vow taken in your name, gotram and nakshatram",
        "Avahanam – invoking the deity",
        "Mantra Japam / Parayanam chanted by the Pandits",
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

ONLINE_STEPS = [
    ("shopping_cart", "Book", "Choose the number of Pandits and book online, or message us on WhatsApp."),
    ("edit_note", "Share Sankalpam details", "Send the names, gotram, nakshatram and rasi for the Sankalpam."),
    ("event_available", "Get the date & live link", "We confirm the date and time (IST and your local time) and send the live video link."),
    ("smart_display", "Join live", "Watch and take part in the Sankalpam from your home, anywhere in the world."),
]
