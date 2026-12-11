"""Second batch of clean service texts: services that showed another service's summary (Nandhi, Bhoo Varaha,
Education Special, Dakshinamoorthy and Dhanvantari Japam showed the Lakshmi Narasimha or Guru text), and
machine-reworded or over-promising texts (“cure any disease”, “black magic”, “Shastrigal.com”). Keyed by slug."""
from django.db import migrations

HOMAM_END = ("All our packages include the Pooja items (Pooja Samagri) and the Pandit Dakshina – there is nothing extra to "
             "buy or pay to the priests.")
JAPAM_END = "The cost may vary depending on the number (count) of mantras chanted."
HOMAM_HOW = "The priests chant the mantras with offerings into the sacred fire."
JAPAM_HOW = "Our Pandits chant the mantras for the count you choose."

NANDHI = ("{name} is dedicated to Nandi, the sacred bull who is Lord Shiva's vehicle, gatekeeper and greatest devotee. "
          "Devotees traditionally speak their prayers into Nandi's ear, trusting him to carry them to Lord Shiva. {how}\n\n"
          "It is traditionally performed on Pradosham, Mondays and Maha Shivaratri, for the removal of obstacles, "
          "success in one's work, patience and steadiness of mind, and the blessings of Lord Shiva.")

VARAHA = ("{name} is dedicated to Lord Bhoo Varaha, the boar avatar of Lord Vishnu who lifted Bhoodevi (Mother Earth) "
          "from the cosmic ocean. Because of this, Bhoo Varaha is worshipped for everything connected with land and "
          "property. {how}\n\n"
          "It is traditionally performed before buying land or building a house, for the smooth settlement of land and "
          "property disputes, at bhoomi pooja and housewarming ceremonies, and for relief from Vastu-related problems.")

EDUCATION = ("{name} is a prayer for students, performed with the mantras of Goddess Saraswathi (the goddess of "
             "learning), Lord Hayagriva (the giver of knowledge) and Lord Dakshinamoorthy (Shiva as the supreme "
             "teacher). {how}\n\n"
             "It is traditionally performed before school and college examinations, at the start of a new academic "
             "year or a course of higher study, and for children who need help with concentration, memory and "
             "confidence. Books and pens are often placed in front of the deity to receive the blessings.")

DAKSHINAMOORTHY = ("{name} is dedicated to Lord Dakshinamoorthy – Lord Shiva as the supreme teacher (Guru), who "
                   "imparts knowledge in silence while seated under the banyan tree, facing south. {how}\n\n"
                   "As the Guru of all Gurus, Dakshinamoorthy is worshipped for knowledge and wisdom, success in "
                   "education and career, clarity in decision-making and peace of mind. It is traditionally performed "
                   "on Thursdays and on Guru Peyarchi, and when an astrologer has suggested a remedy for Guru (Jupiter).")

DHANVANTARI = ("{name} is dedicated to Lord Dhanvantari, the form of Lord Vishnu who emerged from the churning of the "
               "ocean (Samudra Manthan) holding the pot of amrita, and who is revered as the god of Ayurveda and "
               "healing. {how}\n\n"
               "It is traditionally performed as a prayer for good health and recovery – during an illness in the "
               "family, before surgery, for elderly parents, and on Dhanvantari Jayanthi (Dhanteras). It is a spiritual "
               "prayer and does not replace medical treatment – many families perform it alongside their doctor's care.")

GANDHARVA = ("{name} is dedicated to Gandharva Raja, Vishvavasu – the king of the Gandharvas, the celestial musicians, "
             "who is traditionally invoked for marriage and harmony between partners. {how}\n\n"
             "It is traditionally performed for young men and women whose marriage is getting delayed, for finding a "
             "suitable partner, and for love, understanding and harmony in married life.")

HARIDRA = ("{name} is dedicated to Haridra Ganapati – Lord Ganesha in a golden-yellow form (“haridra” means turmeric), "
           "worshipped with turmeric. {how}\n\n"
           "Haridra Ganapati is traditionally worshipped for the removal of obstacles in marriage and property matters, "
           "for protection from negative influences, and for success, prosperity and steady progress towards one's goals.")

LN = ("{name} is dedicated to Lord Lakshmi Narasimha – Lord Narasimha, the fierce lion-faced avatar of Lord Vishnu who "
      "protected his devotee Prahlada, seated together with Goddess Lakshmi in a peaceful, blessing form. {how}\n\n"
      "Narasimha protects his devotees from fear and danger, and Lakshmi brings prosperity and harmony, so the two are "
      "worshipped together for courage, protection from negative influences, good health and peace and prosperity in "
      "the family. Narasimha Jayanthi, in the month of Vaikasi, is especially auspicious.")

PRATYANGIRA = ("{name} is dedicated to Goddess Pratyangira Devi, a fierce form of the Divine Mother with the face of a "
               "lion, also known as Atharvana Bhadrakali and Narasimhi. “Prati” means reverse and “Angira” means attack – "
               "she is worshipped for turning back harm sent towards her devotees. {how}\n\n"
               "It is traditionally performed for protection from negative influences, enemies and the evil eye "
               "(drishti), and for courage and confidence in difficult times. Amavasya (new moon) days are considered "
               "especially auspicious.")


def text(template, name, kind, how=None):
    how = how or (HOMAM_HOW if kind == "homam" else JAPAM_HOW)
    return template.format(name=name, how=how) + "\n\n" + (HOMAM_END if kind == "homam" else JAPAM_END)


TEXTS = {
    # slug: (short description, description)
    "nandhi-homam": ("A Homam to Nandi, Lord Shiva's vehicle and gatekeeper, for the removal of obstacles and Shiva's blessings.",
                     text(NANDHI, "Nandhi Homam", "homam")),
    "nandhi-mantra-japam": ("The Nandi mantra chanted for the removal of obstacles and the blessings of Lord Shiva.",
                            text(NANDHI, "Nandhi Mantra Japam", "japam")),
    "bhoo-varaha-homam": ("A Homam to Lord Bhoo Varaha for land and property matters, house construction and Vastu.",
                          text(VARAHA, "Bhoo Varaha Homam", "homam")),
    "bhoo-varaha-japam": ("The Bhoo Varaha mantra chanted for land and property matters, house construction and Vastu.",
                          text(VARAHA, "Bhoo Varaha Japam", "japam")),
    "education-special-homam": ("A Homam for students with the mantras of Saraswathi, Hayagriva and Dakshinamoorthy – for concentration, memory and success in studies.",
                                text(EDUCATION, "Education Special Homam", "homam")),
    "education-special-japam": ("The mantras of Saraswathi, Hayagriva and Dakshinamoorthy chanted for students – for concentration, memory and success in studies.",
                                text(EDUCATION, "Education Special Japam", "japam")),
    "dakshinamoorthy-homam": ("A Homam to Lord Dakshinamoorthy, the supreme Guru, for knowledge, wisdom and success in education and career.",
                              text(DAKSHINAMOORTHY, "Dakshinamoorthy Homam", "homam")),
    "dakshinamoorthy-japam": ("The Dakshinamoorthy mantra chanted for knowledge, wisdom and success in education and career.",
                              text(DAKSHINAMOORTHY, "Dakshinamoorthy Japam", "japam")),
    "dhanvantari-homam": ("A Homam to Lord Dhanvantari, the god of Ayurveda and healing – a prayer for good health and recovery.",
                          text(DHANVANTARI, "Dhanvantari Homam", "homam")),
    "dhanvantari-japam": ("The Dhanvantari mantra chanted as a prayer for good health and recovery.",
                          text(DHANVANTARI, "Dhanvantari Japam", "japam")),
    "gandharva-raja-homam": ("A Homam to Gandharva Raja for a suitable life partner and harmony in married life.",
                             text(GANDHARVA, "Gandharva Raja Homam", "homam")),
    "gandharva-raja-mantra-japam": ("The Gandharva Raja mantra chanted for a suitable life partner and harmony in married life.",
                                    text(GANDHARVA, "Gandharva Raja Mantra Japam", "japam")),
    "haridra-ganapati-mantra-homam": ("A Homam to Haridra Ganapati, the golden form of Ganesha, for the removal of obstacles in marriage and property matters.",
                                      text(HARIDRA, "Haridra Ganapati Mantra Homam", "homam")),
    "haridra-ganapati-mantra-japam": ("The Haridra Ganapati mantra chanted for the removal of obstacles in marriage and property matters.",
                                      text(HARIDRA, "Haridra Ganapati Mantra Japam", "japam")),
    "lakshmi-narasimha-homam": ("A Homam to Lord Lakshmi Narasimha for protection, courage, good health and prosperity in the family.",
                                text(LN, "Lakshmi Narasimha Homam", "homam")),
    "lakshmi-narasimha-mantra-japam": ("The Lakshmi Narasimha mantra chanted for protection, courage, good health and prosperity in the family.",
                                       text(LN, "Lakshmi Narasimha Mantra Japam", "japam")),
    "narasimha-homam": ("A Homam to Lord Narasimha, the protector of his devotees, for courage and protection from fear and negative influences.",
                        "Narasimha Homam is dedicated to Lord Narasimha, the fierce lion-faced avatar of Lord Vishnu who "
                        "appeared from a pillar to protect his young devotee Prahlada. The priests chant the Narasimha "
                        "mantras with offerings into the sacred fire.\n\n"
                        "Lord Narasimha is worshipped for courage, protection from fear, enemies and negative influences, "
                        "and relief in difficult times. It is traditionally performed on Narasimha Jayanthi in the month of "
                        "Vaikasi, on Swathi nakshatra days and during difficult planetary periods.\n\n" + HOMAM_END),
    "pratyangira-devi-homam": ("A Homam to Goddess Pratyangira Devi for protection from negative influences, enemies and the evil eye.",
                               text(PRATYANGIRA, "Pratyangira Devi Homam", "homam",
                                    "The priests chant her mantras with offerings into the sacred fire, traditionally "
                                    "including dried red chillies.")),
    "pratyangira-devi-mantra-japam": ("The Pratyangira Devi mantra chanted for protection from negative influences, enemies and the evil eye.",
                                      text(PRATYANGIRA, "Pratyangira Devi Mantra Japam", "japam")),
    "mahalakshmi-japam": ("The Sri Suktam and Lakshmi mantras chanted for prosperity at home, growth in income and relief from money troubles.",
                          "Mahalakshmi Japam is the chanting of the Sri Suktam and the mantras of Goddess Mahalakshmi, the "
                          "consort of Lord Vishnu and the goddess of wealth, prosperity and well-being. Our Pandits chant "
                          "them for the count you choose, with the Sankalpam in your name, gotram and nakshatram.\n\n"
                          "It is traditionally performed for prosperity at home, growth in business and income, relief from "
                          "debts and money troubles, and peace and harmony in the family – especially on Fridays, during "
                          "the Mahalakshmi Vratham, on Diwali and on Varalakshmi Vratham.\n\n" + JAPAM_END),
}


def forwards(apps, schema_editor):
    Service = apps.get_model("services", "Service")
    for slug, (short, desc) in TEXTS.items():
        Service.objects.filter(slug=slug).update(short_description=short, description=desc)


class Migration(migrations.Migration):
    dependencies = [("services", "0041_rewrite_service_texts")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
