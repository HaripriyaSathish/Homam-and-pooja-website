"""Third batch of clean service texts, from a read-through of every remaining description: machine-reworded
English (“Ruler Ganapati”, “Enemas”, “stink eyes”, “pulverize the foes”), health claims and Japam pages that
described themselves as a Homam. Keyed by slug."""
from django.db import migrations

HOMAM_END = ("All our packages include the Pooja items (Pooja Samagri) and the Pandit Dakshina – there is nothing extra to "
             "buy or pay to the priests.")
JAPAM_END = "The cost may vary depending on the number (count) of mantras chanted."
HOMAM_HOW = "The priests chant the mantras with offerings into the sacred fire."
JAPAM_HOW = "Our Pandits chant the mantras for the count you choose."

T = {}

T["drishti"] = ("{name} is dedicated to Goddess Drishti Durga, the form of Durga who removes drishti – the effect of the "
                "evil eye and of jealousy or ill will from others. “Drishti” means sight; a look filled with envy is "
                "traditionally believed to bring obstacles, illness and loss of peace. {how}\n\n"
                "It is traditionally performed when the family faces repeated obstacles without a clear reason, after a "
                "new home, vehicle or business, after a celebration, and for children – and especially during Navaratri.")
T["sudarshana"] = ("{name} is dedicated to Lord Sudarshana, the divine discus (chakra) of Lord Vishnu, which protects "
                   "his devotees and removes negativity. {how}\n\n"
                   "It is traditionally performed for protection from enemies and negative influences, for the removal "
                   "of obstacles and fear, for good health and well-being, and at a housewarming or the start of a new "
                   "venture. Ekadashi and Saturdays are considered auspicious.")
T["aghora"] = ("{name} is dedicated to Aghora Pashupatha – Lord Shiva as Aghora, one of his five faces (Sadyojata, "
               "Vamadeva, Aghora, Tatpurusha and Ishana), invoked with the powerful Pashupatha mantra. {how}\n\n"
               "It is traditionally performed for protection from enemies, the evil eye (drishti) and negative "
               "influences, for the removal of doshas, and for courage and inner strength in difficult times.")
T["upanishad"] = ("{name} is performed with the Ganapati Atharvashirsha (Ganapati Upanishad), the Vedic hymn that "
                  "praises Lord Ganesha as the supreme being and the remover of obstacles. {how}\n\n"
                  "Lord Ganesha is worshipped before every new beginning. This ritual is traditionally performed for the "
                  "removal of obstacles, success in studies and work, clarity of mind and peace in the family – "
                  "especially on Vinayaka Chaturthi, Sankatahara Chaturthi and Wednesdays.")
T["hayagriva"] = ("{name} is dedicated to Lord Hayagriva, the horse-faced avatar of Lord Vishnu who restored the Vedas "
                  "and is revered as the giver of knowledge and learning. {how}\n\n"
                  "It is traditionally performed for students – before examinations and competitive tests, at the start "
                  "of higher studies and for better concentration and memory – and by teachers, writers and anyone "
                  "beginning a new course of learning.")
T["purusha"] = ("{name} is performed with the Purusha Suktam, the Rig Vedic hymn that describes the cosmic being "
                "(Purusha) from whom all creation arises, and which is recited in worship of Lord Vishnu. {how}\n\n"
                "It is traditionally performed for the well-being of a mother and child during pregnancy, as a prayer "
                "for children, and for peace, health and prosperity in the family.")
T["santana"] = ("{name} is dedicated to Lord Krishna as Santana Gopala – the divine child, worshipped as the giver and "
                "protector of children. {how}\n\n"
                "It is traditionally performed by couples praying for the blessing of a child, during pregnancy for the "
                "health of the mother and baby, and for the well-being of children.")
T["kartavirya"] = ("{name} is dedicated to Kartaveeryarjuna, the legendary thousand-armed king who is traditionally "
                   "invoked to recover what has been lost. {how}\n\n"
                   "It is traditionally performed as a prayer for the recovery of lost or stolen property, for news of a "
                   "missing person, and for the return of money that is owed.")
T["aditya"] = ("{name} is performed with the Aditya Hridayam, the hymn to the Sun God taught by the sage Agastya to Lord "
               "Rama on the battlefield before his victory over Ravana (Valmiki Ramayana, Yuddha Kanda). {how}\n\n"
               "It is traditionally performed for courage and confidence, victory in difficult situations, success in "
               "government work and leadership roles, and good health – especially on Sundays and on Makara Sankranti.")
T["bhagya"] = ("{name} is performed with the Bhagya Suktam from the Rig Veda, a hymn praying for good fortune, prosperity "
               "and success. {how}\n\n"
               "It is traditionally performed for good fortune and prosperity, success in business and career, and "
               "before important new beginnings.")
T["vastu"] = ("{name} honours Vastu Purusha and the guardian deities of the eight directions, so that a home, office or "
              "plot is in harmony with them. {how}\n\n"
              "It is traditionally performed before moving into a new home or office, at a housewarming, after major "
              "renovation, before starting construction, and when Vastu-related problems are suspected in a building.")
T["aikyamatya"] = ("{name} is performed with the Aikyamatya Suktam from the Rig Veda – “aikyam” means unity – a hymn "
                   "praying for harmony and togetherness. {how}\n\n"
                   "It is traditionally performed for harmony between husband and wife, unity in the family, and good "
                   "understanding between business partners. It often ends with a Dampathi Pooja for a couple.")
T["bhoodevi"] = ("{name} is dedicated to Bhoodevi, Mother Earth, the consort of Lord Vishnu and a form of Goddess "
                 "Lakshmi. {how}\n\n"
                 "It is traditionally performed before bhoomi pooja and construction, for land and property matters, "
                 "for good harvests and the prosperity of the household, and to seek forgiveness for disturbing the "
                 "earth when building.")
T["saraswathi"] = ("{name} is dedicated to Goddess Saraswathi, the goddess of knowledge, music, the arts and speech. "
                   "{how}\n\n"
                   "It is traditionally performed for students before examinations and at the start of a new academic "
                   "year, for children beginning their education (Vidyarambham), and for musicians, artists and "
                   "teachers – especially on Saraswathi Pooja and Vasant Panchami. Books and pens are often placed "
                   "before the Goddess for her blessings.")
T["varahi"] = ("{name} is dedicated to Goddess Maha Varahi, one of the Saptamatrikas and the commander of the army of "
               "Goddess Lalitha Tripura Sundari, worshipped as a powerful protector of her devotees. {how}\n\n"
               "It is traditionally performed for protection from enemies and negative influences, success in court "
               "cases and disputes, courage and confidence, and prosperity – especially on Panchami tithi and during "
               "Ashada (Varahi) Navaratri.")


def text(key, name, kind, how=None):
    how = how or (HOMAM_HOW if kind == "homam" else JAPAM_HOW)
    return T[key].format(name=name, how=how) + "\n\n" + (HOMAM_END if kind == "homam" else JAPAM_END)


TEXTS = {
    "drishti-durga-homam": ("A Homam to Goddess Drishti Durga to remove the effects of the evil eye and repeated obstacles.",
                            text("drishti", "Drishti Durga Homam", "homam")),
    "sudarshana-mantra-japam": ("The Sudarshana mantra chanted for protection, the removal of obstacles and well-being.",
                                text("sudarshana", "Sudarshana Mantra Japam", "japam")),
    "aghora-pashupatha-homam": ("A Homam to Lord Shiva as Aghora with the Pashupatha mantra, for protection from enemies, drishti and negative influences.",
                                text("aghora", "Aghora Pashupatha Homam", "homam")),
    "aghora-pashupatha-mantra-japam": ("The Aghora Pashupatha mantra chanted for protection from enemies, drishti and negative influences.",
                                       text("aghora", "Aghora Pashupatha Mantra Japam", "japam")),
    "ganapati-upanishad-homam": ("A Homam with the Ganapati Upanishad (Atharvashirsha) for the removal of obstacles and success in new beginnings.",
                                 text("upanishad", "Ganapati Upanishad Homam", "homam")),
    "ganapati-upanishad-mantra-japam": ("The Ganapati Upanishad (Atharvashirsha) chanted for the removal of obstacles and success in new beginnings.",
                                        text("upanishad", "Ganapati Upanishad Mantra Japam", "japam")),
    "hayagreeva-mantra-japam": ("The Hayagriva mantra chanted for students – for concentration, memory and success in examinations.",
                                text("hayagriva", "Hayagreeva Mantra Japam", "japam")),
    "purusha-suktam-mantra-japam": ("The Purusha Suktam chanted for a healthy pregnancy, the blessing of children and peace in the family.",
                                    text("purusha", "Purusha Suktam Mantra Japam", "japam")),
    "santhana-gopala-japam": ("The Santana Gopala mantra chanted by couples praying for the blessing of a child.",
                              text("santana", "Santhana Gopala Japam", "japam")),
    "karthyaveeryarjuna-homam": ("A Homam to Kartaveeryarjuna, traditionally performed as a prayer to recover lost or stolen property.",
                                 text("kartavirya", "Karthyaveeryarjuna Homam", "homam")),
    "karthyaveeryarjuna-japam": ("The Kartaveeryarjuna mantra chanted as a prayer to recover lost or stolen property.",
                                 text("kartavirya", "Karthyaveeryarjuna Japam", "japam")),
    "aditya-hridaya-homam": ("A Homam with the Aditya Hridayam, the hymn to the Sun God, for courage, success and good health.",
                             text("aditya", "Aditya Hridaya Homam", "homam")),
    "aditya-hridaya-japam": ("The Aditya Hridayam chanted for courage, success and good health.",
                             text("aditya", "Aditya Hridaya Japam", "japam")),
    "bhagya-suktam-japam": ("The Bhagya Suktam chanted for good fortune, prosperity and success.",
                            text("bhagya", "Bhagya Suktam Japam", "japam")),
    "vastu-japam": ("The Vastu mantras chanted for harmony in a new home, office or plot.",
                    text("vastu", "Vastu Japam", "japam")),
    "aikyamatya-suktam-japam": ("The Aikyamatya Suktam chanted for harmony between husband and wife and unity in the family.",
                                text("aikyamatya", "Aikyamatya Suktam Japam", "japam")),
    "bhoodevi-japam": ("The Bhoodevi mantras chanted for land and property matters and the prosperity of the household.",
                       text("bhoodevi", "Bhoodevi Japam", "japam")),
    "saraswathi-homam": ("A Homam to Goddess Saraswathi for students, musicians and artists – for knowledge, memory and success in studies.",
                         text("saraswathi", "Saraswathi Homam", "homam")),
    "saraswathi-japam": ("The Saraswathi mantra chanted for students, musicians and artists – for knowledge, memory and success in studies.",
                         text("saraswathi", "Saraswathi Japam", "japam")),
    "maha-varahi-homam": ("A Homam to Goddess Maha Varahi for protection, success in disputes, courage and prosperity.",
                          text("varahi", "Maha Varahi Homam", "homam")),
    "maha-varahi-japam": ("The Maha Varahi mantra chanted for protection, success in disputes, courage and prosperity.",
                          text("varahi", "Maha Varahi Japam", "japam")),
    "griha-pravesam": (None,
                       "Griha Pravesam (Gruhapravesam) is the ceremony performed before a family moves into a new home – "
                       "“griha” means home and “pravesam” means entering. It purifies the house and invites the blessings "
                       "of the deities, the planets and Vastu Purusha, so that the family lives there in health, peace "
                       "and prosperity.\n\n"
                       "The ceremony includes Ganapathi Pooja, Punyahavachanam, Vastu Pooja and Vastu Shanthi Homam, "
                       "Navagraha Homam and Lakshmi Pooja, followed by entering the home with the kalasam and boiling "
                       "milk in the new kitchen. It is done on an auspicious date and time (muhurtham) chosen from the "
                       "family's horoscope.\n\n" + HOMAM_END),
}

# Small wording fixes inside otherwise good texts.
REPLACE = {
    "budha-homam": [("relief from nerve-related ailments", "clear thinking and communication")],
    "surya-narayana-homam": [("relief from eye and heart ailments and better health", "good health, vitality and success")],
    "maha-rudra-ati-rudra-homam": [("long-standing illness", "long-standing troubles")],
    "ketu-homam": [("relief from long-standing illness", "relief from long-standing troubles")],
    "durga-japam": [("Durga Homam is", "Durga Japam is")],
    "shiva-japam": [("Shiva Homam is", "Shiva Japam is")],
    "lalitha-sahasranama-japam": [("Lalitha Sahasranama Homam is", "Lalitha Sahasranama Japam is")],
    "vishnu-sahasranama-japam": [("Vishnu Sahasranama Homam is", "Vishnu Sahasranama Japam is")],
    "karya-siddhi-ganapathy-japam": [("Karya Siddhi Ganapati Homam is", "Karya Siddhi Ganapati Japam is")],
    "shatru-samhara-japam": [("Satrusamhara Homam is", "Shatru Samhara Japam is")],
    "subramanya-moola-mantra-japam": [("Subramanya Moola Mantra Homam is", "Subramanya Moola Mantra Japam is")],
    "ayush-japam": [("so this homam is carried out", "so this japam is carried out")],
    "ayush-homam": [("Ayusa Homam", "Ayush Homam")],
}


def forwards(apps, schema_editor):
    Service = apps.get_model("services", "Service")
    for slug, (short, desc) in TEXTS.items():
        fields = {"description": desc}
        if short:
            fields["short_description"] = short
        Service.objects.filter(slug=slug).update(**fields)
    for slug, pairs in REPLACE.items():
        s = Service.objects.filter(slug=slug).first()
        if not s:
            continue
        for old, new in pairs:
            s.description = s.description.replace(old, new)
            s.short_description = s.short_description.replace(old, new)
        s.save(update_fields=["description", "short_description"])


class Migration(migrations.Migration):
    dependencies = [("services", "0042_rewrite_service_texts_2")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
