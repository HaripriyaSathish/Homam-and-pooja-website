"""Locations menu: every country from the 'Countries we serve' list, keeping the existing ones."""
from django.db import migrations
from django.utils.text import slugify

# country name (as on the site) -> new name, code, order, cities [(name, code)]
COUNTRIES = [
    ("USA", "USA", "USA", 1, []),
    ("India", "India", "IN", 2, []),
    ("United Kingdom", "United Kingdom", "UK", 3, [("Manchester", "MAN"), ("Birmingham", "BHM")]),
    ("Canada", "Canada", "CA", 4, [("Vancouver", "VAN")]),
    ("Australia", "Australia", "AU", 5, [("Perth", "PER")]),
    ("UAE", "UAE & Gulf", "UAE", 6, [("Abu Dhabi", "AUH"), ("Doha", "DOH")]),
    ("Singapore", "Singapore & Asia", "SG", 7, [("Kuala Lumpur", "KL")]),
    ("Europe & more", "Europe & more", "EU", 8, [("Germany", "DE"), ("France", "FR"), ("Netherlands", "NL"),
                                                 ("Ireland", "IE"), ("Switzerland", "CH")]),
]


def add(apps, schema_editor):
    Country = apps.get_model("core", "Country")
    City = apps.get_model("core", "City")
    for old, name, code, order, cities in COUNTRIES:
        country = Country.objects.filter(name=old).first() or Country.objects.filter(name=name).first()
        if country is None:
            country = Country.objects.create(name=name, code=code, order=order)
        elif country.name != name:
            country.name = name
            country.save(update_fields=["name"])
        start = country.cities.count()
        for i, (city, ccode) in enumerate(cities):
            if country.cities.filter(name=city).exists():
                continue
            slug = slugify(f"{city}-{name}")[:120]
            if City.objects.filter(slug=slug).exists():
                continue
            City.objects.create(country=country, name=city, code=ccode, slug=slug, order=start + i + 1)


class Migration(migrations.Migration):
    dependencies = [("core", "0012_video_section_proxy")]
    operations = [migrations.RunPython(add, migrations.RunPython.noop)]
