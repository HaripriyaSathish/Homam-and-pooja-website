"""Daily Pooja: the old text described a home-kit subscription (“curated packages”, “balance the seven chakras”) and
how to do the pooja yourself. Replace it with what the service is – our priests perform the pooja daily in your name."""
from django.db import migrations

SHORT = "Our priests perform a pooja every day in your name, gotram and nakshatram – booked by the month."
DESC = (
    "With Daily Pooja, our Shastrigal perform a pooja for you every day – ideal for families who cannot visit a temple "
    "regularly, live abroad, or want daily worship during an important period such as an illness in the family, "
    "examinations, a new job or a difficult planetary period.\n\n"
    "On the first day the priest takes the Sankalpam in your name, gotram and nakshatram. Every day after that he "
    "performs abhishekam, archana, naivedyam and aarti to your chosen deity, with your Sankalpam, for the period you book.\n\n"
    "Tell us your chosen deity and the start date when you book. All our packages include the Pooja items (Pooja "
    "Samagri) and the Pandit Dakshina – there is nothing extra to buy or pay to the priests."
)


def forwards(apps, schema_editor):
    apps.get_model("services", "Service").objects.filter(slug="daily-pooja").update(short_description=SHORT, description=DESC)


class Migration(migrations.Migration):
    dependencies = [("services", "0043_rewrite_service_texts_3")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
