from django.contrib import admin
from django.utils.html import format_html

from .models import BlogCategory, Post


@admin.register(BlogCategory)
class BlogCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "order")
    list_editable = ("order",)
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ("title", "picture", "category", "published_on", "is_published")
    list_editable = ("is_published",)
    list_filter = ("is_published", "category", "published_on")
    search_fields = ("title", "content")
    date_hierarchy = "published_on"
    prepopulated_fields = {"slug": ("title",)}
    filter_horizontal = ("related_services",)
    save_on_top = True
    fieldsets = (
        ("Post", {"fields": ("title", "slug", "category", "excerpt", "content")}),
        ("Picture", {"fields": ("image", "image_alt", "old_image_url")}),
        ("Related services", {"fields": ("related_services",)}),
        ("Publishing", {"fields": (("published_on", "is_published"), "author")}),
        ("SEO (Google search)", {"fields": ("meta_title", "meta_description"), "classes": ("collapse",)}),
    )

    @admin.display(description="Picture")
    def picture(self, obj):
        url = obj.picture_url
        return format_html('<img src="{}" style="height:40px;border-radius:4px">', url) if url else "–"
