"""Use the blog pictures brought over from the old website (media/blog/<slug>.webp, resized to 1200 px wide)
instead of loading them from shastrigal.net, which goes away when the domain moves to this site."""
from pathlib import Path

from django.conf import settings
from django.db import migrations


def forwards(apps, schema_editor):
    Post = apps.get_model("blog", "Post")
    folder = Path(settings.MEDIA_ROOT) / "blog"
    for post in Post.objects.filter(image=""):
        if (folder / f"{post.slug}.webp").exists():
            post.image = f"blog/{post.slug}.webp"
            post.old_image_url = ""
            post.save(update_fields=["image", "old_image_url"])


class Migration(migrations.Migration):
    dependencies = [("blog", "0002_import_old_posts")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
