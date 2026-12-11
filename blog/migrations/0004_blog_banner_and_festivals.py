"""Blog page banner: picture (media/banners/blog_banner.webp) and clearer text – only if the banner still has the
first default text, so nothing typed in admin is overwritten. Posts about festivals move to the Festivals category."""
import re

from django.db import migrations

FESTIVALS = r"navaratri|navratri|diwali|deepavali|chaturthi|akshaya|tritiya|mahalaya|pitru paksha|ekadasi|ekadashi|shivaratri|" \
            r"varalakshmi|aadi|kanda sh?asti|sankranti|purattasi|jayanthi|jayanti|durgashtami|new year|perukku|full moon|pournami|" \
            r"pradosh|guru peyarchi|transit"


def forwards(apps, schema_editor):
    Page = apps.get_model("core", "Page")
    Page.objects.filter(slug="blog", banner_title="Our", banner_highlight="Blog").update(
        banner_tag="SHASTRIGAL BLOG",
        banner_title="Homam, Pooja &",
        banner_highlight="Festival Guides",
        banner_subtitle="What each Homam, Pooja and mantra means, when it is performed, and how your family can take "
                        "part live from anywhere in the world.",
        banner_image="banners/blog_banner.webp",
        banner_image_alt="A devotee joining a live online pooja on a laptop at home, beside a Ganesha idol and pooja items",
    )
    BlogCategory = apps.get_model("blog", "BlogCategory")
    Post = apps.get_model("blog", "Post")
    festivals = BlogCategory.objects.filter(name="Festivals").first()
    if festivals:
        for post in Post.objects.exclude(category=festivals).exclude(category__name="Mantras"):
            if re.search(FESTIVALS, post.title, re.I):
                post.category = festivals
                post.save(update_fields=["category"])


class Migration(migrations.Migration):
    dependencies = [("blog", "0003_attach_local_pictures")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
