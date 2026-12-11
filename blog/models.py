from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify


class BlogCategory(models.Model):
    name = models.CharField("Category name", max_length=100)
    slug = models.SlugField("Web address name", max_length=120, unique=True, blank=True)
    order = models.PositiveIntegerField("Position", default=0)

    class Meta:
        ordering = ["order", "name"]
        verbose_name = "Blog Category"
        verbose_name_plural = "Blog Categories"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)[:120] or "category"
        super().save(*args, **kwargs)


class PostQuerySet(models.QuerySet):
    def published(self):
        return self.filter(is_published=True, published_on__lte=timezone.localdate())


class Post(models.Model):
    title = models.CharField("Title", max_length=220)
    slug = models.SlugField("Web address name", max_length=230, unique=True, blank=True,
                            help_text="Filled from the title. Posts brought over from the old website keep their old web address name.")
    category = models.ForeignKey(BlogCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name="posts",
                                 verbose_name="Category")
    image = models.ImageField("Main picture", upload_to="blog/", blank=True)
    old_image_url = models.URLField("Picture link from the old website", max_length=500, blank=True,
                                    help_text="Used only while no Main picture is uploaded.")
    image_alt = models.CharField("Picture description (alt text)", max_length=250, blank=True,
                                 help_text="Describes the picture for Google and screen readers. Empty = the title.")
    excerpt = models.TextField("Short summary (on the blog list)", max_length=400, blank=True,
                               help_text="One or two sentences. Empty = the start of the post.")
    content = models.TextField("Post text", help_text="Press Enter twice for a new paragraph. Start a line with “## ” for a "
                                                      "heading and with “- ” for a bullet point.")
    related_services = models.ManyToManyField("services.Service", blank=True, related_name="blog_posts",
                                              verbose_name="Related services",
                                              help_text="Shown under the post with a Book button, and the post is "
                                                        "shown on these service pages.")
    author = models.CharField("Written by", max_length=100, blank=True, default="Shastrigal")
    published_on = models.DateField("Publish date", default=timezone.localdate,
                                    help_text="A future date keeps the post hidden until that day.")
    is_published = models.BooleanField("Published", default=True)
    meta_title = models.CharField("SEO title", max_length=200, blank=True, help_text="Empty = “Title | Website name”.")
    meta_description = models.CharField("SEO description", max_length=300, blank=True, help_text="Empty = the short summary.")
    old_url = models.URLField("Address on the old website", max_length=500, blank=True, editable=False)
    created_at = models.DateTimeField("Added on", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    objects = PostQuerySet.as_manager()

    class Meta:
        ordering = ["-published_on", "-id"]
        verbose_name = "Blog Post"
        verbose_name_plural = "Blog Posts"

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title)[:220] or "post"
            slug, n = base, 2
            while Post.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug, n = f"{base}-{n}", n + 1
            self.slug = slug
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("blog:detail", args=[self.slug])

    @property
    def picture_url(self):
        return self.image.url if self.image else self.old_image_url

    @property
    def summary(self):
        if self.excerpt:
            return self.excerpt
        first = next((b for b in self.content.split("\n\n") if b.strip() and not b.startswith(("## ", "- "))), "")
        return (first[:220] + "…") if len(first) > 220 else first

    @property
    def reading_minutes(self):
        return max(1, round(len(self.content.split()) / 200))
