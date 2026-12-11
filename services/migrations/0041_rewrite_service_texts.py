"""Clean, accurate texts for the services whose descriptions had machine-reworded English, copied third-party text,
medical “cure” claims, old prices (₹799 / ₹300 / Rs 5000) or the old “anywhere in Chennai/Tamilnadu/Bangalore” line.
Each Homam text ends with the package line and each Japam text with the mantra-count line, as before.
Slugs are not changed, so old web addresses keep working."""
from django.db import migrations

HOMAM_END = ("All our packages include the Pooja items (Pooja Samagri) and the Pandit Dakshina – there is nothing extra to "
             "buy or pay to the priests.")
JAPAM_END = "The cost may vary depending on the number (count) of mantras chanted."

NAVAGRAHA = ("{name} is offered to the nine planets (Navagrahas) – Surya (Sun), Chandra (Moon), Angaraka (Mars), "
             "Budha (Mercury), Guru (Jupiter), Shukra (Venus), Shani (Saturn), Rahu and Ketu. In Vedic astrology the "
             "position of these planets in one's horoscope is believed to influence health, career, relationships and "
             "peace of mind.\n\n"
             "{how}\n\n"
             "It is traditionally performed during a difficult dasha or transit, before important events such as a "
             "wedding, a new home or a new business, on birthdays, or once a year for overall well-being. If your "
             "astrologer has suggested a Navagraha remedy, share it with us and our priests will include it in the Sankalpam.")

MRITYUNJAYA = ("{name} is dedicated to Lord Shiva as Mrityunjaya – “the one who conquers death”. The Maha Mrityunjaya "
               "mantra from the Rig Veda, also called the Tryambaka mantra, is {how}.\n\n"
               "According to tradition, Lord Shiva protected the young devotee Markandeya from Yama, the god of death, "
               "and this mantra has been chanted ever since as a prayer for long life, good health and protection. "
               "Families commonly book it during an illness in the family, before surgery, on birthdays and Ayush "
               "celebrations, or during a difficult planetary period.\n\n"
               "It is a spiritual prayer and does not replace medical treatment – many families perform it alongside "
               "their doctor's care.")

RUDRA = ("{name} is dedicated to Lord Shiva in his form as Rudra. {how} the Sri Rudram (Namakam and Chamakam) from the "
         "Krishna Yajur Veda – one of the most revered of all Vedic hymns.\n\n"
         "The Sri Rudram praises every aspect of Shiva and asks for his protection and blessings. It is traditionally "
         "performed for peace of mind, good health, the removal of negative influences and spiritual growth, and is "
         "especially popular on Mondays, Pradosham and Maha Shivaratri.")

PARVATHI = ("{name} is dedicated to Goddess Parvathi, who through her devotion and penance won Lord Shiva as her husband. "
            "The Swayamvara Parvathi mantra is {how} as a prayer for a suitable life partner.\n\n"
            "It is traditionally performed by – or on behalf of – young men and women whose marriage is getting "
            "delayed, and by families who are looking for the right alliance. Many families also perform it before an "
            "engagement, or when their astrologer has suggested it as a remedy for delay in marriage.")

ANJANEYA = ("{name} is dedicated to Lord Hanuman (Anjaneya), the devoted servant of Lord Rama, known for his strength, "
            "courage, wisdom and devotion. {how}\n\n"
            "Lord Hanuman is worshipped for courage and confidence, protection from fear and negative influences, "
            "success in difficult tasks and good health. It is traditionally performed on Tuesdays and Saturdays, on "
            "Hanuman Jayanthi, and during Shani dasha or Sade Sati, as Hanuman is believed to ease the effects of Saturn.")

ANNAPURNA = ("{name} is dedicated to Goddess Annapurna, a form of Goddess Parvathi who is the giver of food and "
             "nourishment – “Anna” means food and “Purna” means full. According to tradition, Lord Shiva himself "
             "sought alms from Annapurna in Kashi (Varanasi), where her famous temple stands today. {how}\n\n"
             "It is a prayer that the home never lacks food and that the family stays nourished and content. It is "
             "traditionally performed at a housewarming, when opening a restaurant or food business, before starting "
             "annadanam, on Akshaya Tritiya and on Fridays.")

BAGLAMUKHI = ("{name} is dedicated to Goddess Baglamukhi, one of the ten Mahavidyas, worshipped together with Goddess "
              "Durga. Baglamukhi is also called Pitambari – the goddess dressed in yellow – and is known for stopping "
              "harmful speech and the actions of enemies, while Durga protects her devotees. {how}\n\n"
              "It is traditionally performed for protection from enemies and negative influences, for success in court "
              "cases and disputes, and for confidence and courage in difficult situations. Yellow flowers, turmeric and "
              "yellow cloth are traditionally used in the worship.")

CHINTAMANI = ("{name} is dedicated to Lord Ganesha as Chintamani – the wish-fulfilling jewel. According to the legend "
              "of the Chintamani temple at Theur, one of the eight Ashtavinayaka temples in Maharashtra, Lord Ganesha "
              "recovered the precious Chintamani jewel for the sage Kapila, who then placed it on Ganesha's neck – "
              "giving him the name Chintamani Vinayaka. {how}\n\n"
              "Chintamani Ganapati is worshipped for peace of mind, clear thinking and freedom from worry (“chinta”), "
              "and for the removal of obstacles in work, business and new ventures.")

HOMAM_HOW = "The priests chant the mantras with offerings into the sacred fire."
JAPAM_HOW = "Our Pandits chant the mantras for the count you choose."


def text(template, name, kind, how=None):
    how = how or (HOMAM_HOW if kind == "homam" else JAPAM_HOW)
    return template.format(name=name, how=how) + "\n\n" + (HOMAM_END if kind == "homam" else JAPAM_END)


# slug: (new name or None, short description, description)
TEXTS = {
    "navagraha-homam": (None, "A Vedic fire ritual to the nine planets, praying for them to be favourable in your horoscope.",
        text(NAVAGRAHA, "Navagraha Homam", "homam",
             "During the Homam the priests invoke each planet with its own mantra and offer its own samidh (sacred wood) "
             "and grain into the fire, praying for the planets to be favourable.")),
    "navagraha-japam": (None, "The mantras of the nine planets chanted by our Pandits, praying for them to be favourable in your horoscope.",
         text(NAVAGRAHA, "Navagraha Japam", "japam",
              "Our Pandits chant the mantra of each planet for the count you choose, with the Sankalpam in your name, "
              "gotram and nakshatram.")),
    "maha-mrityunjaya-homam": (None, "The Maha Mrityunjaya mantra offered into the sacred fire – a prayer to Lord Shiva for long life, good health and protection.",
        text(MRITYUNJAYA, "Maha Mrityunjaya Homam", "homam",
             "chanted with offerings into the sacred fire, traditionally with durva grass, amrita (giloy) twigs and sesame")),
    "mrityunjaya-japam": (None, "The Maha Mrityunjaya mantra chanted by our Pandits – a prayer to Lord Shiva for long life, good health and protection.",
         text(MRITYUNJAYA, "Mrityunjaya Japam", "japam", "chanted by our Pandits for the count you choose")),
    "rudra-homam": (None, "The Sri Rudram chanted with offerings into the sacred fire – a prayer to Lord Shiva for peace, health and protection.",
         text(RUDRA, "Rudra Homam", "homam", "The priests make offerings into the sacred fire while chanting")),
    "rudra-mantra-japam": (None, "The Sri Rudram chanted by our Pandits – a prayer to Lord Shiva for peace, health and protection.",
         text(RUDRA, "Rudra Mantra Japam", "japam",
              "Our Pandits chant, for the number of rounds you choose (for example Ekadasa Rudram – 11 rounds),")),
    "pavamana-mantra-japam": (None, "The Pavamana hymns of the Rig Veda chanted for purification of the home, the mind and past karma.",
         "Pavamana Suktam is a group of hymns from the Rig Veda addressed to Soma Pavamana – “the purifier”. In Pavamana "
         "Mantra Japam our Pandits chant these hymns for the count you choose, with the Sankalpam in your name, gotram "
         "and nakshatram.\n\n"
         "The Pavamana hymns are traditionally chanted for purification – of the home, of the mind and of past karma. "
         "They are recited during abhishekam, at the start of important rituals and whenever a family wishes to begin "
         "afresh with peace and positivity.\n\n" + JAPAM_END),
    "swayamvara-parvathi-homam": (None, "A Homam to Goddess Parvathi, traditionally performed as a prayer for a suitable life partner and to remove delays in marriage.",
          text(PARVATHI, "Swayamvara Parvathi Homam", "homam", "chanted with offerings into the sacred fire")),
    "swayamvara-parvathi-japam": (None, "The Swayamvara Parvathi mantra chanted as a prayer for a suitable life partner and to remove delays in marriage.",
         text(PARVATHI, "Swayamvara Parvathi Japam", "japam", "chanted by our Pandits for the count you choose")),
    "mahalakshmi-homam": (None, "A Homam to Goddess Mahalakshmi for prosperity at home, growth in business and relief from money troubles.",
         "Mahalakshmi Homam is dedicated to Goddess Mahalakshmi, the consort of Lord Vishnu and the goddess of wealth, "
         "prosperity and well-being. The priests chant the Sri Suktam and Lakshmi mantras and make offerings into the "
         "sacred fire.\n\n"
         "It is traditionally performed for prosperity at home, growth in business and income, relief from debts and "
         "money troubles, and peace and harmony in the family. Fridays, Diwali, Varalakshmi Vratham, Akshaya Tritiya "
         "and the Tamil month of Aadi are considered especially auspicious, and it is often performed at a housewarming "
         "or the opening of a new business.\n\n" + HOMAM_END),
    "laxhmi-kubera-pooja": ("Lakshmi Kubera Pooja", "Goddess Lakshmi and Lord Kubera worshipped together for prosperity and steady income.",
         "Lakshmi Kubera Pooja honours Goddess Lakshmi, the goddess of wealth and prosperity, together with Lord Kubera, "
         "the guardian of wealth. Lakshmi brings prosperity and Kubera helps to preserve and grow it, so the two are "
         "worshipped together.\n\n"
         "The Pooja includes Ganapathi Pooja, the Sankalpam, Lakshmi and Kubera mantras, archana and naivedyam. It is "
         "traditionally performed on Diwali (especially Dhanteras), Akshaya Tritiya and Fridays, at the start of a new "
         "business or financial year, and by families who wish for steady income and relief from money troubles.\n\n"
         + HOMAM_END),
    "anjaneya-homam": (None, "A Homam to Lord Hanuman for courage, protection from fear and success in difficult tasks.",
          text(ANJANEYA, "Anjaneya Homam", "homam",
               "The priests chant the Hanuman moola mantra and stotras with offerings into the sacred fire.")),
    "anjaneya-mantra-japam": (None, "The Hanuman moola mantra chanted for courage, protection from fear and success in difficult tasks.",
         text(ANJANEYA, "Anjaneya Mantra Japam", "japam",
              "Our Pandits chant the Hanuman moola mantra for the count you choose.")),
    "ashlesha-bali-mantra-japam": (None, "A traditional ritual for the Naga devatas on Ashlesha nakshatra, performed for Sarpa and Kala Sarpa dosha.",
         "Ashlesha Bali is a traditional ritual for the Naga devatas (serpent deities), performed on the day of the "
         "Ashlesha nakshatra – the star ruled by the serpents. It is widely observed in South India, especially at "
         "Kukke Subramanya.\n\n"
         "It is traditionally performed by people whose horoscope shows Sarpa dosha or Kala Sarpa dosha, and by "
         "families praying for relief from long delays in marriage or childbirth, or for the blessings of the Naga "
         "devatas on the family. Our Pandits chant the Naga and Subramanya mantras for the count you choose, with the "
         "Sankalpam in your name, gotram and nakshatram.\n\n" + JAPAM_END),
    "annapurna-homam": (None, "A Homam to Goddess Annapurna, the giver of food, so that the home never lacks food and the family stays content.",
          text(ANNAPURNA, "Annapurna Homam", "homam")),
    "annapurna-mantra-japam": (None, "The Annapurna mantra chanted so that the home never lacks food and the family stays content.",
         text(ANNAPURNA, "Annapurna Mantra Japam", "japam")),
    "dhathri-havana-pooja": (None, "A Karthika-month ritual worshipping the sacred Amla (Nellikai) tree with Lord Damodara, for health and prosperity.",
          "Dhathri Havana is a traditional ritual performed in the month of Karthika to worship the Dhatri (Amla / "
          "Nellikai) tree, which is sacred to Lord Vishnu and Goddess Lakshmi. The tree is worshipped along with Lord "
          "Damodara (Krishna), followed by a Homam with the Dhatri mantras.\n\n"
          "Traditionally the new season's amla is used only after the Dhathri Havana, and the ritual is followed by "
          "Vana Bhojana – a meal shared near the tree with Brahmins and Suvasinis. It is performed for good health, "
          "prosperity and the blessings of Lord Vishnu and Goddess Lakshmi.\n\n" + HOMAM_END),
    "baglamukhi-durga-homam": (None, "Goddess Baglamukhi and Goddess Durga invoked for protection from enemies, success in disputes and courage.",
          text(BAGLAMUKHI, "Baglamukhi Durga Homam", "homam")),
    "baglamukhi-durga-mantra-japam": (None, "The Baglamukhi mantra chanted for protection from enemies, success in disputes and courage.",
         text(BAGLAMUKHI, "Baglamukhi Durga Mantra Japam", "japam")),
    "chintamani-ganapati-homam": (None, "A Homam to Lord Ganesha as Chintamani, the wish-fulfilling jewel, for peace of mind and success in new ventures.",
          text(CHINTAMANI, "Chintamani Ganapati Homam", "homam")),
    "chintamani-ganapati-japam": (None, "The Chintamani Ganapati mantra chanted for peace of mind, clear thinking and success in new ventures.",
         text(CHINTAMANI, "Chintamani Ganapati Japam", "japam")),
    "sri-lakshmi-ganapathi-homam": (None, "Lord Ganesha and Goddess Lakshmi worshipped together – for an obstacle-free start and lasting prosperity.",
         "Sri Lakshmi Ganapathi Homam invokes Lord Ganesha, the remover of obstacles, together with Goddess Lakshmi, the "
         "goddess of wealth and prosperity. The priests chant the Lakshmi Ganapathi mantras with offerings into the "
         "sacred fire.\n\n"
         "Ganesha clears the path and Lakshmi brings prosperity, so this Homam is a favourite for new beginnings – New "
         "Year's Day, Vinayaka Chaturthi, a housewarming, the opening of a business or the start of a new job. It is "
         "also performed for career growth, business success and the well-being of the family.\n\n" + HOMAM_END),
    "jupiter-transit-in-taurus-guru-peyarchi": ("Guru Peyarchi (Jupiter Transit) Pooja",
         "A Pooja for Guru (Jupiter) when he moves into a new rasi – praying for his blessings in the year ahead.",
         "Guru Peyarchi is the day Guru (Jupiter) moves from one rasi (zodiac sign) to the next, about once a year. "
         "Jupiter is the planet of wisdom, prosperity, children and good fortune, so his new position is believed to "
         "shape the year ahead for every rasi.\n\n"
         "On Guru Peyarchi our priests perform Guru Pooja and Guru Homam with the Sankalpam in your name, gotram and "
         "nakshatram – praying for Jupiter's blessings, and for relief for those rasis where his transit is considered "
         "difficult. You can take part online on Zoom or Google Meet. We announce the date and the booking details "
         "before each transit."),
}


def forwards(apps, schema_editor):
    Service = apps.get_model("services", "Service")
    for slug, (name, short, desc) in TEXTS.items():
        s = Service.objects.filter(slug=slug).first()
        if not s:
            continue
        if name:
            s.name = name
        s.short_description = short
        s.description = desc
        s.save(update_fields=["name", "short_description", "description"])
    # Ganapathi Homam In Chennai: drop the old “Rs 5000 – Rs 20,000” cost paragraph (prices are on the page).
    s = Service.objects.filter(slug="ganapathi-homam-in-chennai").first()
    if s and "Cost of Ganapathi Homam" in s.description:
        start = s.description.index("Cost of Ganapathi Homam")
        end = s.description.find("Significance & Benefits", start)
        s.description = s.description[:start] + (s.description[end:] if end != -1 else "")
        s.description = s.description.replace("shastrigals follows", "Shastrigals follow").replace("advise of the shastrigals", "advice of the Shastrigals")
        s.save(update_fields=["description"])


class Migration(migrations.Migration):
    dependencies = [("services", "0040_clear_generic_durations")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
