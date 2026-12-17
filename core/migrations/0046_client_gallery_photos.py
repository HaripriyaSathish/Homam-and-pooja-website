"""Client's ritual photos (sent as a PDF, Dec 2026) added to the gallery.
The WebP files are in media/gallery/. They come after the five photos already shown;
captions, alt text, ritual type and order can be changed in admin → Gallery Photos."""
from django.db import migrations

# file name (in media/gallery/), caption, alt text, ritual type, big tile
PHOTOS = [
    ("homam-priests-offering", "Priests making offerings into the homam fire",
     "Two priests in traditional dress offering flowers into a blazing homa kundam", "homam", False),
    ("homam-priests-seated-kundam", "Priests seated around the homa kundam",
     "A group of priests seated around a stepped homa kundam with the fire lit", "homam", True),
    ("homam-group-offering", "Everyone offering together into the sacred fire",
     "Priests and family members reaching forward to offer into the rising homam flames", "homam", False),
    ("homam-priest-tending-fire", "A priest tending the homam fire",
     "A priest tending the fire in front of a flower-decorated altar with a red curtain behind", "homam", False),
    ("homam-garland-offering", "Offering a flower garland during the homam",
     "A priest holding up a jasmine and rose garland beside the homam fire", "homam", False),
    ("deeparadhana-lamp", "Deeparadhana with the multi-wick lamp",
     "A priest holding a lit multi-wick brass lamp in front of the decorated altar", "pooja", False),
    ("purnahuti-in-fire", "The purnahuti bundle in the sacred fire",
     "A red cloth offering bundle burning in the homam fire", "homam", False),
    ("amman-alankaram", "The Goddess decorated for the pooja",
     "A decorated idol of the Goddess under a golden arch, with two priests performing the pooja", "pooja", True),
    ("homam-rising-fire", "Priests offering as the fire rises",
     "Priests seated around a stepped homa kundam offering into tall flames", "homam", False),
    ("homam-silk-offering", "Offering silk into the homa kundam",
     "A priest placing a pink silk offering into the homam fire, with priests seated around", "homam", False),
    ("homam-priest-chanting", "A priest chanting with raised hands",
     "A priest raising both hands while chanting at the homam, with other priests seated nearby", "homam", False),
    ("purnahuti-silk-offering", "Purnahuti: the final silk offering",
     "A priest lifting a pink silk bundle above the homa kundam for the final offering", "homam", False),
    ("pooja-materials-vastrams", "Pooja materials and new vastrams laid out",
     "Ghee, honey, vibhuti, turmeric, coconuts, new veshtis and flower-decorated kalasams laid out on the floor", "preparation", False),
    ("kalasam-navagraha-setup", "The kalasam and navagraha setup with fruits",
     "A decorated kalasam with navagraha cloths, fruits, bananas and coconuts on a bed of flower petals", "preparation", False),
    ("brick-homa-kundam-round", "A round brick homa kundam ready for the ritual",
     "A circular homa kundam built of bricks, decorated with white kolam dots", "preparation", False),
    ("deity-altar-kalasams", "The deity altar with decorated kalasams",
     "A flower-decorated deity with kalasams on each side and fruit offerings on a red and yellow altar", "pooja", False),
    ("temple-homam-prayer", "Prayers at a temple homam",
     "A priest with folded hands beside a marble homa kundam, with a sadhu seated across", "homam", False),
    ("temple-homam-offering", "Offering at a temple homam",
     "A priest making an offering into a marble homa kundam decorated with flowers", "homam", False),
    ("homam-two-priests", "Two priests performing a homam",
     "Two priests seated by a small homa kundam, one holding an offering and one praying", "homam", False),
    ("pooja-fresh-flowers", "Fresh flowers for the pooja",
     "Close-up of pink, yellow and red flowers gathered for the pooja", "preparation", False),
    ("large-homam-temple", "A large homam at a temple",
     "Priests seated around a large brick homa kundam with a big fire in a temple hall", "homam", True),
    ("brick-homa-kundam-large", "A large brick homa kundam being prepared",
     "A large teardrop-shaped homa kundam built of bricks and decorated with kolam dots", "preparation", False),
    ("homam-priests-circle-offering", "Priests offering together around the fire",
     "Seven priests seated in a circle making offerings into a small homam fire", "homam", False),
    ("kalasam-flower-kolam", "The kalasam on a flower kolam",
     "A decorated kalasam on a large kolam made of red, yellow and white flowers", "preparation", False),
    ("kalasam-flower-kolam-closeup", "Close-up of the decorated kalasam",
     "Close view of the flower-decorated kalasam with navagraha cloths and coconuts", "preparation", False),
]
FIRST_POSITION = 6  # after the five photos shown today


def add_photos(apps, schema_editor):
    Photo = apps.get_model("core", "GalleryImage")
    for i, (name, caption, alt, cat, big) in enumerate(PHOTOS):
        Photo.objects.get_or_create(image=f"gallery/{name}.webp", defaults=dict(
            title=caption, alt_text=alt, category=cat, is_large=big,
            order=FIRST_POSITION + i, is_active=True))


def remove_photos(apps, schema_editor):
    apps.get_model("core", "GalleryImage").objects.filter(
        image__in=[f"gallery/{p[0]}.webp" for p in PHOTOS]).delete()


class Migration(migrations.Migration):
    dependencies = [("core", "0045_alter_policypage_slug")]
    operations = [migrations.RunPython(add_photos, remove_photos)]
