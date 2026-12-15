"""The deity each Homam / Japam / Pooja is offered to – shown in the “About <deity>”, “Also known as”,
“Who is it for?” and “Best days” boxes on the service page.

First matching keyword (in the service name, lower case) wins, so the more specific names come first.
A service's own fields in admin (Deity section) always take the place of these texts.
Ceremonies with no single deity (Griha Pravesam, Wedding, Kumbabhishekam…) have no entry: the boxes stay hidden.

Each entry: (keywords, {
    "title": shown as “About <title>”,
    "about": short paragraph,
    "names": other names (chips),
    "names_label": optional heading instead of “Also known as”,
    "days": [(label, value)] – traditional days for the ritual,
    "for": [who usually books it],
})
"""

GANESHA = {
    "title": "Lord Ganesha",
    "about": "Lord Ganesha, the elephant-faced son of Lord Shiva and Goddess Parvati, is the remover of obstacles "
             "and the lord of beginnings. Every Vedic ritual starts with a prayer to him, and devotees seek his "
             "blessings before a new home, business, journey or any important step.",
    "names": ["Ganapathi", "Vinayaka", "Vighneshwara", "Gajanana", "Ekadanta", "Lambodara", "Pillaiyar"],
    "days": [("Tithi", "Chaturthi – Sankatahara and Vinayaka Chaturthi"), ("Festival", "Vinayaka Chaturthi"),
             ("Occasion", "Before a new home, business or venture")],
    "for": ["Families starting something new – a home, a business, a job or studies",
            "Anyone facing repeated delays or obstacles in their work",
            "Devotees who wish to begin the year or a special day with Ganesha's blessings"],
}
SHIVA = {
    "title": "Lord Shiva",
    "about": "Lord Shiva, one of the Trimurti, is worshipped as Rudra – the auspicious one who removes ignorance "
             "and fear. The Sri Rudram from the Yajur Veda is chanted in his praise, and he is prayed to for "
             "peace of mind, health and spiritual strength.",
    "names": ["Rudra", "Mahadeva", "Shankara", "Parameshwara", "Neelakantha", "Nataraja", "Pashupati"],
    "days": [("Weekday", "Monday (Somavaram)"), ("Tithi", "Pradosham – Trayodashi"), ("Festival", "Maha Shivaratri"),
             ("Month", "Karthikai Mondays")],
    "for": ["Devotees seeking peace of mind and relief from stress",
            "Families praying for the health and well-being of their members",
            "Anyone who wishes to mark Pradosham or Shivaratri with a Vedic ritual"],
}
MRITYUNJAYA = {
    "title": "Lord Shiva as Mrityunjaya",
    "about": "Mrityunjaya – “the one who conquers death” – is the form of Lord Shiva invoked by the Maha "
             "Mrityunjaya Mantra from the Rig Veda. Devotees chant it for long life, good health and protection "
             "during illness or difficult times.",
    "names": ["Maha Mrityunjaya", "Tryambaka", "Rudra", "Kalantaka", "Mahadeva"],
    "days": [("Nakshatra", "Your birth star (Janma Nakshatra)"), ("Weekday", "Monday"),
             ("Occasion", "Birthdays, recovery from illness, before surgery")],
    "for": ["Families praying for a member's health or recovery",
            "Elders, on their birthday by star, for long life",
            "Anyone going through a fearful or difficult period"],
}
PASHUPATHA = {
    "title": "Lord Shiva as Aghora Pashupatha",
    "about": "Aghora is the fierce, protective face of Lord Shiva, and Pashupati is Shiva as the lord of all "
             "beings. The Pashupatha mantra is chanted for strong protection and to overcome serious obstacles "
             "and negative influences.",
    "names": ["Aghoramurthy", "Pashupati", "Rudra", "Pashupatinatha"],
    "days": [("Tithi", "Ashtami, Amavasya"), ("Weekday", "Sunday or Monday")],
    "for": ["Devotees seeking protection from negative influences",
            "Anyone facing strong opposition or long-standing troubles"],
}
DURGA = {
    "title": "Goddess Durga",
    "about": "Goddess Durga is the Divine Mother as the protector, who defeated the demon Mahishasura. "
             "As Chandi she is praised in the 700 verses of the Devi Mahatmyam (Durga Saptashati), and she is "
             "prayed to for courage, protection and victory over difficulties.",
    "names": ["Chandi", "Ambika", "Bhavani", "Mahishasuramardini", "Katyayani", "Durgai Amman"],
    "days": [("Weekday", "Tuesday, Friday"), ("Tithi", "Ashtami, Navami"), ("Festival", "Navaratri")],
    "for": ["Families seeking protection and strength in hard times",
            "Devotees who wish to honour the Goddess during Navaratri",
            "Anyone facing fear, enemies or negative influences"],
}
LALITHA = {
    "title": "Goddess Lalitha Tripura Sundari",
    "about": "Goddess Lalitha Tripura Sundari is the Divine Mother as supreme beauty and grace, worshipped in the "
             "Sri Vidya tradition through the Sri Chakra. Her thousand names, the Lalitha Sahasranama, are "
             "chanted for harmony, prosperity and spiritual growth.",
    "names": ["Lalitha", "Rajarajeshwari", "Shodashi", "Kameshwari", "Sri Vidya", "Kamakshi"],
    "days": [("Weekday", "Friday"), ("Tithi", "Pournami (full moon), Panchami"), ("Festival", "Navaratri, Lalitha Panchami")],
    "for": ["Families seeking harmony and happiness at home",
            "Devotees following the Sri Vidya path",
            "Anyone praying for prosperity and inner peace"],
}
VARAHI = {
    "title": "Goddess Varahi",
    "about": "Goddess Varahi is one of the Saptha Matrikas and the commander (Dandanatha) of Goddess Lalitha's army. "
             "With the face of a boar, she is a fierce but loving protector, prayed to for victory, courage and "
             "protection from enemies.",
    "names": ["Maha Varahi", "Dandanatha", "Dandini", "Panchami", "Varahi Amman"],
    "days": [("Tithi", "Panchami"), ("Festival", "Ashada (Varahi) Navaratri"), ("Time", "Evening, after sunset")],
    "for": ["Devotees facing enemies, disputes or court cases",
            "Anyone seeking courage and protection",
            "Families praying for success in their work"],
}
PRATYANGIRA = {
    "title": "Goddess Pratyangira Devi",
    "about": "Goddess Pratyangira, with the face of a lion, is a fierce form of the Divine Mother who appeared to "
             "calm Lord Narasimha. She is prayed to for protection from negative energies and to turn back harm "
             "sent towards the devotee.",
    "names": ["Atharvana Bhadrakali", "Narasimhi", "Siddhi Lakshmi"],
    "days": [("Tithi", "Amavasya (new moon), Ashtami"), ("Weekday", "Sunday")],
    "for": ["Devotees seeking protection from negative energies",
            "Anyone facing hidden enemies or repeated troubles"],
}
BAGLAMUKHI = {
    "title": "Goddess Baglamukhi",
    "about": "Goddess Baglamukhi is one of the ten Mahavidyas. Dressed in yellow, she is pictured holding the "
             "tongue of a demon – the power to silence and stop harm. She is prayed to for victory in disputes "
             "and protection from enemies.",
    "names": ["Bagalamukhi", "Pitambara Devi", "Bagala"],
    "days": [("Weekday", "Thursday"), ("Festival", "Baglamukhi Jayanti")],
    "for": ["Devotees facing court cases or disputes",
            "Anyone seeking protection from enemies and harmful speech"],
}
MATANGI = {
    "title": "Goddess Raja Matangi",
    "about": "Goddess Matangi, one of the ten Mahavidyas, is the minister (Mantrini) of Goddess Lalitha and the "
             "goddess of speech, music and learning. She is prayed to for wisdom, eloquence and success in the "
             "arts.",
    "names": ["Raja Shyamala", "Mantrini", "Shyamala", "Matangi"],
    "days": [("Festival", "Navaratri"), ("Tithi", "Navami")],
    "for": ["Students, teachers and artists", "Anyone whose work depends on speech – speakers, singers, lawyers"],
}
MAHAVIDYA = {
    "title": "The Dasa Mahavidyas",
    "about": "The Dasa Mahavidyas are ten forms of the Divine Mother, each a path of wisdom. Together they show "
             "every side of the Goddess – from the fierce Kali to the gentle Kamala – and are worshipped for "
             "protection, wisdom and fulfilment.",
    "names": ["Kali", "Tara", "Tripura Sundari", "Bhuvaneshwari", "Bhairavi", "Chinnamasta", "Dhumavati",
              "Bagalamukhi", "Matangi", "Kamala"],
    "names_label": "The ten Mahavidyas",
    "days": [("Festival", "Navaratri, Gupta Navaratri"), ("Tithi", "Ashtami, Navami")],
    "for": ["Devotees of the Divine Mother seeking her full blessings",
            "Anyone seeking protection, wisdom and spiritual growth"],
}
PARVATHI = {
    "title": "Goddess Parvathi",
    "about": "Goddess Parvathi, the consort of Lord Shiva, won his hand through her devotion and penance. As "
             "Swayamvara Parvathi she is prayed to for a good marriage, and as Gauri for a happy married life.",
    "names": ["Uma", "Gauri", "Girija", "Ambika", "Shakti"],
    "days": [("Weekday", "Friday, Monday"), ("Festival", "Navaratri")],
    "for": ["Those waiting for a suitable marriage alliance", "Parents praying for their children's marriage"],
}
UMA_MAHESHWARA = {
    "title": "Uma Maheshwara – Lord Shiva and Goddess Parvathi",
    "about": "Uma Maheshwara is Lord Shiva together with Goddess Parvathi (Uma) – the ideal divine couple. They are "
             "worshipped together for harmony, understanding and lasting happiness in married life.",
    "names": ["Shiva Parvathi", "Gauri Shankar", "Ardhanarishvara"],
    "days": [("Weekday", "Monday"), ("Tithi", "Pradosham")],
    "for": ["Couples praying for harmony in their marriage", "Those waiting for a suitable marriage alliance"],
}
LAKSHMI = {
    "title": "Goddess Mahalakshmi",
    "about": "Goddess Mahalakshmi, the consort of Lord Vishnu, is the goddess of wealth, prosperity and good "
             "fortune. She rose from the churning of the milk ocean seated on a lotus, and is praised in the "
             "Sri Suktam and the Kanakadhara Stotram.",
    "names": ["Sri", "Kamala", "Padma", "Hari Priya", "Indira", "Thayar"],
    "days": [("Weekday", "Friday"), ("Tithi", "Pournami (full moon)"),
             ("Festival", "Diwali, Varalakshmi Vratam, Akshaya Tritiya")],
    "for": ["Families praying for prosperity and financial stability",
            "Business owners at the start of a new year or venture",
            "Anyone seeking peace and abundance at home"],
}
ASHTA_LAKSHMI = dict(LAKSHMI, title="Ashta Lakshmi – the eight forms of Goddess Lakshmi",
                     about="Ashta Lakshmi are the eight forms of Goddess Lakshmi, each granting a different kind of "
                           "wealth – from food and courage to children, knowledge and victory.",
                     names=["Adi Lakshmi", "Dhanya Lakshmi", "Dhairya Lakshmi", "Gaja Lakshmi", "Santana Lakshmi",
                            "Vijaya Lakshmi", "Vidya Lakshmi", "Dhana Lakshmi"],
                     names_label="The eight forms")
KUBERA = {
    "title": "Goddess Lakshmi and Lord Kubera",
    "about": "Lord Kubera is the treasurer of the gods and the guardian of wealth, and Goddess Lakshmi is the "
             "source of all prosperity. They are worshipped together so that wealth comes in and also stays.",
    "names": ["Vaishravana", "Dhanapati", "Yaksharaja", "Kuberan", "Sri Mahalakshmi"],
    "days": [("Weekday", "Friday, Thursday"), ("Festival", "Dhanteras, Diwali, Akshaya Tritiya")],
    "for": ["Business owners and traders", "Families seeking financial stability and savings"],
}
VISHNU = {
    "title": "Lord Vishnu",
    "about": "Lord Vishnu, the preserver in the Trimurti, protects dharma and comes to the world in his avatars "
             "such as Rama and Krishna. His thousand names, the Vishnu Sahasranama, are chanted for peace, health "
             "and prosperity.",
    "names": ["Narayana", "Hari", "Perumal", "Govinda", "Madhava", "Achyuta"],
    "days": [("Tithi", "Ekadashi"), ("Nakshatra", "Shravana (Thiruvonam)"), ("Month", "Purattasi Saturdays")],
    "for": ["Families praying for peace and protection", "Devotees of Lord Vishnu and Perumal"],
}
LAKSHMI_NARAYANA = dict(VISHNU, title="Lord Lakshmi Narayana",
                        about="Lakshmi Narayana is Lord Vishnu together with Goddess Lakshmi – protection and "
                              "prosperity side by side. They are worshipped together for a peaceful, prosperous home "
                              "and a happy married life.",
                        names=["Lakshmi Narayana", "Sri Narayana", "Perumal and Thayar", "Hari and Sri"])
SATYANARAYANA = {
    "title": "Lord Satyanarayana",
    "about": "Lord Satyanarayana is Lord Vishnu as the embodiment of truth. The Satyanarayana Pooja and its katha "
             "(story) from the Skanda Purana are performed to give thanks and to seek blessings at happy moments "
             "in the family.",
    "names": ["Vishnu", "Narayana", "Satyadeva"],
    "days": [("Tithi", "Pournami (full moon)"), ("Occasion", "Housewarming, weddings, birthdays, new beginnings")],
    "for": ["Families marking a happy occasion", "Anyone wishing to give thanks for a wish fulfilled"],
}
PURUSHA = dict(VISHNU, title="Lord Narayana – the Purusha",
               about="The Purusha Suktam of the Rig Veda praises the cosmic being, the Purusha, from whom all creation "
                     "comes. It is chanted in worship of Lord Narayana for peace, progeny and well-being.",
               names=["Narayana", "Vishnu", "Virat Purusha", "Parama Purusha"])
NARASIMHA = {
    "title": "Lord Narasimha",
    "about": "Lord Narasimha, the man-lion avatar of Lord Vishnu, appeared from a pillar to protect his young "
             "devotee Prahlada from Hiranyakashipu. With Goddess Lakshmi on his lap as Lakshmi Narasimha, he is "
             "both a fierce protector and a giver of peace.",
    "names": ["Nrisimha", "Narasingha", "Lakshmi Narasimha", "Ugra Narasimha", "Yoga Narasimha"],
    "days": [("Nakshatra", "Swathi"), ("Festival", "Narasimha Jayanti"), ("Time", "Evening (Pradosha kalam)")],
    "for": ["Devotees seeking protection from fear and enemies", "Anyone facing sudden troubles or danger"],
}
SUDARSHANA = {
    "title": "Lord Sudarshana",
    "about": "Sudarshana is the divine discus (chakra) of Lord Vishnu, worshipped as a deity in his own right. "
             "He is prayed to for protection, for removing negative energies and for clearing the way to success.",
    "names": ["Sudarshana Chakra", "Chakrathazhwar", "Sudarshana Perumal", "Chakraraja"],
    "days": [("Nakshatra", "Chitra"), ("Festival", "Sudarshana Jayanti (Aani Chitra)")],
    "for": ["Families seeking protection from negative energies",
            "Anyone facing obstacles in health, work or legal matters"],
}
SANTANA_GOPALA = {
    "title": "Lord Santana Gopala",
    "about": "Santana Gopala is Lord Krishna as a baby, lying in the lap of Yashoda. Couples pray to him for the "
             "blessing of a child and for the health of their children.",
    "names": ["Bala Krishna", "Bala Gopala", "Krishna", "Gopala"],
    "days": [("Festival", "Krishna Jayanti (Gokulashtami)"), ("Nakshatra", "Rohini"), ("Tithi", "Ekadashi")],
    "for": ["Couples praying for a child", "Parents praying for their children's health"],
}
KARTHAVEERYA = {
    "title": "Sri Karthaveeryarjuna",
    "about": "Karthaveeryarjuna was a great king of the Haihaya dynasty, blessed with a thousand arms by Lord "
             "Dattatreya, and is traditionally regarded as an amsha of the Sudarshana Chakra. He is prayed to for "
             "recovering lost things, money or property.",
    "names": ["Kartavirya Arjuna", "Sahasrarjuna", "Sahasrabahu"],
    "days": [],
    "for": ["Anyone trying to recover lost money, property or belongings", "Those waiting for dues to be paid back"],
}
SURYA = {
    "title": "Lord Surya",
    "about": "Lord Surya, the Sun, is the first of the Navagrahas and the giver of light, health and energy. "
             "The Aditya Hridayam, taught by Sage Agastya to Lord Rama, is chanted in his praise.",
    "names": ["Aditya", "Suryanarayana", "Ravi", "Bhaskara", "Surya Bhagavan"],
    "days": [("Weekday", "Sunday"), ("Festival", "Ratha Saptami, Pongal (Makara Sankranti)")],
    "for": ["Those with a weak Sun in their horoscope", "Anyone praying for health, eyesight and confidence"],
}
CHANDRA = {
    "title": "Lord Chandra",
    "about": "Lord Chandra, the Moon, is one of the Navagrahas and rules the mind and emotions. He is prayed to "
             "for peace of mind, good sleep and emotional balance.",
    "names": ["Soma", "Chandran", "Indu", "Nishakara"],
    "days": [("Weekday", "Monday"), ("Tithi", "Pournami (full moon)")],
    "for": ["Those with a weak Moon in their horoscope", "Anyone seeking peace of mind"],
}
ANGARAKA = {
    "title": "Lord Angaraka (Mars)",
    "about": "Lord Angaraka, the planet Mars, is one of the Navagrahas and rules courage, energy, land and "
             "siblings. He is prayed to for relief from Kuja (Chevvai) Dosha, especially before marriage.",
    "names": ["Mangal", "Kuja", "Chevvai", "Bhauma"],
    "days": [("Weekday", "Tuesday")],
    "for": ["Those with Kuja (Chevvai) Dosha before marriage", "Anyone with land or property matters"],
}
BUDHA = {
    "title": "Lord Budha (Mercury)",
    "about": "Lord Budha, the planet Mercury, is one of the Navagrahas and rules intelligence, speech, "
             "communication and business. He is prayed to for learning and success in trade.",
    "names": ["Budhan", "Saumya", "Mercury"],
    "days": [("Weekday", "Wednesday")],
    "for": ["Students and those in business or communication", "Those with a weak Mercury in their horoscope"],
}
GURU = {
    "title": "Lord Guru (Jupiter)",
    "about": "Lord Guru, Brihaspati, is the teacher of the gods and the planet Jupiter among the Navagrahas. "
             "He rules wisdom, children, marriage and good fortune, and his transit (Guru Peyarchi) is watched "
             "closely each year.",
    "names": ["Brihaspati", "Vyazhan", "Devaguru", "Jupiter"],
    "days": [("Weekday", "Thursday"), ("Occasion", "Guru Peyarchi (Jupiter transit)")],
    "for": ["Those waiting for marriage or children", "Anyone affected by an unfavourable Guru Peyarchi"],
}
SHUKRA = {
    "title": "Lord Shukra (Venus)",
    "about": "Lord Shukra, the planet Venus, is the teacher of the asuras and one of the Navagrahas. He rules "
             "comfort, beauty, the arts, vehicles and married happiness.",
    "names": ["Sukran", "Shukracharya", "Bhargava", "Velli"],
    "days": [("Weekday", "Friday")],
    "for": ["Couples praying for harmony", "Those with a weak Venus in their horoscope"],
}
SHANI = {
    "title": "Lord Shani (Saturn)",
    "about": "Lord Shani, the planet Saturn and son of Surya, is one of the Navagrahas. He gives the results of "
             "one's karma and is prayed to during Sade Sati, Ashtama Shani and Shani transits.",
    "names": ["Shaneeswaran", "Sani Bhagavan", "Manda", "Saneeshwara"],
    "days": [("Weekday", "Saturday"), ("Occasion", "Sade Sati, Ashtama Shani, Shani Peyarchi")],
    "for": ["Those going through Sade Sati or Ashtama Shani", "Anyone facing long delays and hardship"],
}
RAHU = {
    "title": "Lord Rahu",
    "about": "Rahu is one of the two shadow planets (chaya grahas) among the Navagrahas. He is prayed to for "
             "relief from Rahu Dosha, sudden troubles and confusion.",
    "names": ["Rahu Bhagavan", "Swarbhanu"],
    "days": [("Time", "Rahu Kalam"), ("Occasion", "Rahu–Ketu Peyarchi (transit)")],
    "for": ["Those with Rahu Dosha or a difficult Rahu period (dasa)", "Anyone facing sudden obstacles"],
}
KETU = {
    "title": "Lord Ketu",
    "about": "Ketu is one of the two shadow planets (chaya grahas) among the Navagrahas, linked with spiritual "
             "growth and detachment. He is prayed to for relief from Ketu Dosha.",
    "names": ["Ketu Bhagavan", "Shikhi"],
    "days": [("Occasion", "Rahu–Ketu Peyarchi (transit)")],
    "for": ["Those with Ketu Dosha or a difficult Ketu period (dasa)", "Anyone seeking clarity and spiritual growth"],
}
RAHU_KETU = {
    "title": "Lord Rahu and Lord Ketu",
    "about": "Rahu and Ketu are the two shadow planets (chaya grahas) among the Navagrahas. They are prayed to "
             "together for relief from Rahu–Ketu and Kala Sarpa Dosha.",
    "names": ["Rahu Bhagavan", "Ketu Bhagavan", "Chaya Grahas"],
    "days": [("Time", "Rahu Kalam"), ("Occasion", "Rahu–Ketu Peyarchi (transit)")],
    "for": ["Those with Rahu–Ketu or Kala Sarpa Dosha", "Anyone facing delays in marriage or work"],
}
NAVAGRAHA = {
    "title": "The Navagrahas",
    "about": "The Navagrahas are the nine planetary deities of Vedic astrology. Each one influences a part of life, "
             "and together they are worshipped so that all nine give favourable results.",
    "names": ["Surya", "Chandra", "Angaraka", "Budha", "Guru", "Shukra", "Shani", "Rahu", "Ketu"],
    "names_label": "The nine Grahas",
    "days": [("Occasion", "Birthdays, the start of a new dasa, planetary transits"),
             ("Nakshatra", "Your birth star (Janma Nakshatra)")],
    "for": ["Anyone going through a difficult planetary period",
            "Families who wish to begin the year with all nine planets' blessings"],
}
NAGA = {
    "title": "The Naga Devatas",
    "about": "The Naga Devatas are the divine serpents, honoured in Vedic tradition as guardians of the earth and "
             "of families. They are prayed to for relief from Sarpa (Naga) Dosha and Kala Sarpa Dosha.",
    "names": ["Nagaraja", "Sarpa Devatas", "Ananta", "Vasuki"],
    "days": [("Tithi", "Panchami"), ("Festival", "Naga Panchami"), ("Nakshatra", "Ashlesha (Ayilyam)")],
    "for": ["Those with Sarpa or Kala Sarpa Dosha", "Families with delays in marriage or children"],
}
MURUGAN = {
    "title": "Lord Murugan",
    "about": "Lord Murugan, the son of Lord Shiva and Goddess Parvati, is the commander of the divine army who "
             "defeated the demon Soorapadman (Soora Samharam). Holding his Vel (spear), he is prayed to for "
             "courage and victory over enemies.",
    "names": ["Subramanya", "Kartikeya", "Skanda", "Shanmukha", "Kumara", "Saravanabhava", "Velan"],
    "days": [("Weekday", "Tuesday"), ("Tithi", "Shashti"), ("Festival", "Kanda Shashti, Thaipusam"),
             ("Nakshatra", "Krittika (Karthigai)")],
    "for": ["Devotees facing enemies, disputes or competition", "Those with Kuja (Chevvai) Dosha",
            "Anyone seeking courage and confidence"],
}
HANUMAN = {
    "title": "Lord Hanuman",
    "about": "Lord Hanuman, the son of Anjana and Vayu, is the greatest devotee of Lord Rama. Known for his "
             "strength, courage and devotion, he is prayed to for protection, health and success in difficult tasks.",
    "names": ["Anjaneya", "Maruti", "Pavanaputra", "Bajrangbali", "Kesari Nandana", "Anjaneyar"],
    "days": [("Weekday", "Saturday, Tuesday"), ("Festival", "Hanuman Jayanti"), ("Nakshatra", "Moolam")],
    "for": ["Anyone seeking courage and protection", "Those going through Shani periods",
            "Students and those facing difficult tasks"],
}
BHAIRAVA = {
    "title": "Lord Kala Bhairava",
    "about": "Lord Kala Bhairava is a fierce form of Lord Shiva and the guardian (Kshetrapala) of temples and of "
             "time itself. As Swarna Akarshana Bhairava he is prayed to for wealth; as Kala Bhairava, for "
             "protection and freedom from fear.",
    "names": ["Bhairava", "Kshetrapala", "Kashi Kotwal", "Dandapani", "Swarna Akarshana Bhairava"],
    "days": [("Tithi", "Ashtami – especially Theipirai (waning) Ashtami"), ("Weekday", "Sunday"),
             ("Festival", "Kala Bhairava Jayanti")],
    "for": ["Devotees seeking protection from fear and negative energies",
            "Families praying for wealth and the return of money owed"],
}
VEERABHADRA = {
    "title": "Lord Veerabhadra",
    "about": "Lord Veerabhadra is a fierce form of Lord Shiva, born from his anger to end Daksha's yagna. Aghora "
             "Veerabhadra is prayed to for protection, courage and victory over enemies.",
    "names": ["Veerabhadran", "Aghora Veerabhadra", "Veerabhadreshwara"],
    "days": [("Weekday", "Tuesday, Sunday"), ("Tithi", "Ashtami")],
    "for": ["Devotees facing enemies or strong opposition", "Anyone seeking courage and protection"],
}
SHARABHA = {
    "title": "Lord Sharabeshwara",
    "about": "Lord Sharabeshwara is a form of Lord Shiva – part bird, part lion – who appeared to calm Lord "
             "Narasimha. He is prayed to for protection from enemies, fear and negative energies.",
    "names": ["Sharabha", "Sarabeswarar", "Sharabheshwara"],
    "days": [("Weekday", "Sunday (Rahu Kalam)")],
    "for": ["Devotees facing enemies or hidden troubles", "Anyone seeking strong protection"],
}
NANDHI = {
    "title": "Lord Nandhi",
    "about": "Lord Nandhi, the sacred bull, is the gatekeeper and vehicle of Lord Shiva and his foremost devotee. "
             "Devotees pray to Nandhi so that their prayers reach Lord Shiva.",
    "names": ["Nandikeshwara", "Nandi Deva", "Rishabha"],
    "days": [("Tithi", "Pradosham – Trayodashi"), ("Weekday", "Monday")],
    "for": ["Devotees of Lord Shiva", "Anyone seeking strength and steady progress"],
}
SARASWATHI = {
    "title": "Goddess Saraswathi",
    "about": "Goddess Saraswathi, the consort of Lord Brahma, is the goddess of knowledge, music, speech and the "
             "arts. Dressed in white and holding the veena, she is prayed to by students and artists.",
    "names": ["Sharada", "Vani", "Bharati", "Vagdevi", "Veenapani"],
    "days": [("Festival", "Saraswathi Pooja (Navaratri), Vasant Panchami"), ("Occasion", "Before exams, Vidyarambham")],
    "for": ["Students before exams or a new course", "Musicians, artists and teachers"],
}
HAYAGRIVA = {
    "title": "Lord Hayagriva",
    "about": "Lord Hayagriva, the horse-faced avatar of Lord Vishnu, restored the Vedas to Lord Brahma. He is the "
             "lord of knowledge and learning, and students pray to him for memory and success in studies.",
    "names": ["Hayagreeva", "Hayavadana", "Vageesha", "Lakshmi Hayagriva"],
    "days": [("Nakshatra", "Shravana (Thiruvonam)"), ("Weekday", "Wednesday, Thursday"), ("Occasion", "Before exams")],
    "for": ["Students before exams or interviews", "Anyone in research, teaching or writing"],
}
DAKSHINAMOORTHY = {
    "title": "Lord Dakshinamoorthy",
    "about": "Lord Dakshinamoorthy is Lord Shiva as the supreme teacher, seated facing south under a banyan tree "
             "and teaching through silence. He is prayed to for wisdom, knowledge and a good teacher.",
    "names": ["Dakshinamurti", "Adi Guru", "Jnana Guru"],
    "days": [("Weekday", "Thursday"), ("Festival", "Guru Purnima")],
    "for": ["Students and seekers of knowledge", "Anyone praying for wisdom and clear thinking"],
}
DHANVANTARI = {
    "title": "Lord Dhanvantari",
    "about": "Lord Dhanvantari, an avatar of Lord Vishnu, rose from the churning of the milk ocean holding the pot "
             "of amrita. He is the physician of the gods and the lord of Ayurveda, prayed to for health and healing.",
    "names": ["Dhanvantri", "Vaidya Narayana", "Adi Vaidya"],
    "days": [("Festival", "Dhanvantari Jayanti (Dhanteras)"), ("Occasion", "Illness, recovery, before surgery")],
    "for": ["Families praying for a member's health or recovery", "Doctors and those in healing work"],
}
ANNAPURNA = {
    "title": "Goddess Annapurna",
    "about": "Goddess Annapurna is a form of Goddess Parvathi as the giver of food and nourishment, worshipped at "
             "Kashi. She is prayed to so that the home is never without food and plenty.",
    "names": ["Annapoorneshwari", "Annapoorani", "Annada"],
    "days": [("Weekday", "Friday"), ("Festival", "Akshaya Tritiya, Annapurna Jayanti")],
    "for": ["Families praying for plenty at home", "Restaurants, caterers and food businesses"],
}
GAYATRI = {
    "title": "Goddess Gayatri",
    "about": "Goddess Gayatri is the personification of the Gayatri Mantra from the Rig Veda, known as the "
             "mother of the Vedas. The mantra is a prayer for a clear, awakened mind.",
    "names": ["Veda Mata", "Savitri", "Gayatri Devi"],
    "days": [("Festival", "Gayatri Japam day (after Avani Avittam), Gayatri Jayanti"), ("Time", "Sunrise")],
    "for": ["Students and seekers of wisdom", "Anyone seeking a clear, peaceful mind"],
}
AYYAPPA = {
    "title": "Lord Ayyappa",
    "about": "Lord Ayyappa, the son of Lord Shiva and Lord Vishnu (as Mohini), is worshipped at Sabarimala as "
             "Dharma Sastha. He is prayed to for discipline, protection and the strength to keep one's vows.",
    "names": ["Dharma Sastha", "Maha Sastha", "Manikanta", "Hariharaputra", "Sabarigirisan"],
    "days": [("Weekday", "Saturday"), ("Season", "Mandala season (Karthikai–Margazhi), Makara Sankranti"),
             ("Nakshatra", "Uthiram")],
    "for": ["Ayyappa devotees, especially in the Mandala season", "Those going through Shani periods"],
}
BHOO_VARAHA = {
    "title": "Lord Bhoo Varaha",
    "about": "Lord Varaha, the boar avatar of Lord Vishnu, lifted Bhoomi Devi (the Earth) from the cosmic ocean. "
             "He is prayed to for land, property and success in property matters.",
    "names": ["Varaha", "Adi Varaha", "Bhu Varaha Swamy", "Varaha Perumal"],
    "days": [("Festival", "Varaha Jayanti"), ("Occasion", "Before buying land or building a home")],
    "for": ["Families buying land or building a home", "Anyone with property disputes"],
}
BHOODEVI = {
    "title": "Goddess Bhoodevi",
    "about": "Goddess Bhoodevi is Mother Earth and a consort of Lord Vishnu. She is prayed to for land, property, "
             "patience and the blessings of the earth.",
    "names": ["Bhumi Devi", "Prithvi", "Bhudevi", "Vasundhara"],
    "days": [("Occasion", "Before buying land or starting construction")],
    "for": ["Families buying land or building a home", "Farmers and those in property work"],
}
GANDHARVA = {
    "title": "Gandharva Raja Vishvavasu",
    "about": "Vishvavasu is the king of the Gandharvas, the celestial musicians. In Vedic tradition he is prayed "
             "to for a suitable marriage partner and a happy married life.",
    "names": ["Vishvavasu", "Gandharva Raja"],
    "days": [],
    "for": ["Those waiting for a suitable marriage alliance", "Parents praying for their children's marriage"],
}
MUNESHWARAN = {
    "title": "Lord Muneeswarar",
    "about": "Lord Muneeswarar is a guardian deity (kaval deivam) worshipped across Tamil Nadu, often seen as an "
             "aspect of Lord Shiva. Families pray to him for protection of the home, land and family.",
    "names": ["Muneeswaran", "Muniyappan", "Muniyandi"],
    "days": [("Weekday", "Tuesday, Friday, Sunday")],
    "for": ["Families seeking protection for their home and land", "Devotees of their kula deivam"],
}
KARUPPASAMY = {
    "title": "Lord Karuppasamy",
    "about": "Lord Karuppasamy is a guardian deity (kaval deivam) of Tamil villages and a kula deivam for many "
             "families. He is prayed to for protection, justice and courage.",
    "names": ["Karuppar", "Karuppannasamy", "Sangili Karuppan", "Pathinettampadi Karuppasamy"],
    "days": [("Weekday", "Tuesday, Friday, Sunday")],
    "for": ["Families for whom Karuppasamy is the kula deivam", "Anyone seeking protection and justice"],
}
VASTU = {
    "title": "Vastu Purusha",
    "about": "Vastu Purusha is the deity of the land and the building on it. Vastu Shanthi honours him so that "
             "the home or workplace is peaceful, healthy and free from Vastu faults.",
    "names": ["Vastu Bhagavan", "Vastu Devata"],
    "days": [("Occasion", "Before Griha Pravesam, after construction or renovation")],
    "for": ["Families moving into a new home", "Owners of offices, shops and factories"],
}


DEITIES = [
    (("lakshmi narasimha", "narasimha"), NARASIMHA),
    (("lakshmi narayana",), LAKSHMI_NARAYANA),
    (("lakshmi kubera", "kubera"), KUBERA),
    (("lakshmi ganapat", "ganapat", "ganesh", "ganapathy", "chintamani"), GANESHA),
    (("baglamukhi",), BAGLAMUKHI),
    (("bhairava",), BHAIRAVA),
    (("uma maheshwara",), UMA_MAHESHWARA),
    (("swayamvara parvathi", "parvathi"), PARVATHI),
    (("pashupatha",), PASHUPATHA),
    (("veerabhadr",), VEERABHADRA),
    (("sharabeshwara",), SHARABHA),
    (("mrityunjaya",), MRITYUNJAYA),
    (("shatru samhara", "subramanya"), MURUGAN),
    (("rahu ketu",), RAHU_KETU),
    (("kala sarpa", "sarpa shanthi", "ashlesha"), NAGA),
    (("rahu",), RAHU),
    (("ketu",), KETU),
    (("kuja dosha", "angaraka"), ANGARAKA),
    (("navagraha",), NAVAGRAHA),
    (("surya", "aditya"), SURYA),
    (("chandra",), CHANDRA),
    (("budha",), BUDHA),
    (("guru (", "guru peyarchi", "brihaspati"), GURU),
    (("shukra",), SHUKRA),
    (("shani",), SHANI),
    (("lalitha", "tripura"), LALITHA),
    (("varahi",), VARAHI),
    (("pratyangira",), PRATYANGIRA),
    (("matangi",), MATANGI),
    (("mahavidya",), MAHAVIDYA),
    (("durga", "chandi", "navaratri"), DURGA),
    (("ashta lakshmi",), ASHTA_LAKSHMI),
    (("lakshmi", "kanakadhara", "sri sukta", "bhagya suktam"), LAKSHMI),
    (("satyanarayana",), SATYANARAYANA),
    (("purusha suk",), PURUSHA),
    (("sudarshana",), SUDARSHANA),
    (("santana gopala", "santhana gopala"), SANTANA_GOPALA),
    (("karthyaveeryarjuna",), KARTHAVEERYA),
    (("vishnu",), VISHNU),
    (("rudra", "shiva"), SHIVA),
    (("nandhi",), NANDHI),
    (("anjaneya", "hanuman"), HANUMAN),
    (("saraswathi",), SARASWATHI),
    (("hayagr",), HAYAGRIVA),
    (("dakshinamoorthy",), DAKSHINAMOORTHY),
    (("dhanvantari",), DHANVANTARI),
    (("annapurna",), ANNAPURNA),
    (("gayatri",), GAYATRI),
    (("ayyappa", "sastha"), AYYAPPA),
    (("bhoo varaha",), BHOO_VARAHA),
    (("bhoodevi",), BHOODEVI),
    (("gandharva",), GANDHARVA),
    (("muneshwaran", "muneeswar"), MUNESHWARAN),
    (("karuppasamy",), KARUPPASAMY),
    (("vastu",), VASTU),
]
