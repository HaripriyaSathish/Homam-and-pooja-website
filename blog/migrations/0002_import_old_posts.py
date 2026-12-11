"""Bring over the 110 posts from the old shastrigal.net blog (blog/data/old_posts.json, taken from its WordPress API).
Web address names are kept as they were, so the old addresses (shastrigal.net/<slug>/) can be redirected to
/blog/<slug>/. Each post is linked to the services its title (or text) names. Pictures still point at the old site
until they are uploaded (Main picture)."""
import json
import re
from pathlib import Path

from django.db import migrations

DATA = Path(__file__).resolve().parent.parent / "data" / "old_posts.json"
GENERIC = {"homam", "japam", "pooja", "puja", "mantra", "online", "days", "daily", "monthly", "special", "in", "chennai", "the", "and", "sri", "maha"}


def keyphrase(name):
    """“Drishti Durga Homam” → “drishti durga”; names left with one short word are skipped."""
    words = [w for w in re.findall(r"[a-z]+", name.lower()) if w not in GENERIC]
    return " ".join(words) if words and len(" ".join(words)) >= 5 else ""


def forwards(apps, schema_editor):
    Post = apps.get_model("blog", "Post")
    BlogCategory = apps.get_model("blog", "BlogCategory")
    Service = apps.get_model("services", "Service")
    Page = apps.get_model("core", "Page")

    if not Page.objects.filter(slug="blog").exists():
        Page.objects.create(slug="blog", title="Blog", menu_title="Blog", show_in_menu=True, show_in_footer=True,
                            menu_order=75, banner_tag="ARTICLES & GUIDES", banner_title="Our",
                            banner_highlight="Blog",
                            banner_subtitle="What each Homam and Pooja means, when it is performed, and how to take part from anywhere in the world.",
                            meta_title="Blog – Homam, Pooja & Festival Guides | Shastrigal",
                            meta_description="Articles on Homams, Poojas, mantras and Hindu festivals from Shastrigal – what each "
                                             "ritual means, when it is performed and how to take part online.")

    services = [(s, keyphrase(s.name)) for s in Service.objects.filter(is_active=True)]
    services = [(s, k) for s, k in services if k]
    cats = {}
    for i, name in enumerate(["Homam & Pooja", "Mantras", "Festivals"]):
        cats[name] = BlogCategory.objects.get_or_create(name=name, defaults={"slug": re.sub(r"[^a-z]+", "-", name.lower()).strip("-"), "order": i})[0]

    for row in json.loads(DATA.read_text(encoding="utf-8")):
        if Post.objects.filter(slug=row["slug"]).exists():
            continue
        post = Post.objects.create(
            slug=row["slug"], title=row["title"], category=cats.get(row["category"], cats["Homam & Pooja"]),
            excerpt=row["excerpt"], content=row["content"], old_image_url=row["old_image_url"], image_alt=row["image_alt"],
            published_on=row["date"], meta_title=row["meta_title"], meta_description=row["meta_description"],
            old_url=row["old_url"], author="Shastrigal", is_published=True)
        title, body = row["title"].lower(), row["content"].lower()
        in_title = [s for s, k in services if k in title]
        in_body = sorted((s for s, k in services if k not in title and k in body), key=lambda s: -body.count(keyphrase(s.name)))
        post.related_services.set((in_title + in_body)[:3])


class Migration(migrations.Migration):
    dependencies = [("blog", "0001_initial"), ("services", "0045_festival_offers"), ("core", "0031_locations_seo_content")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
