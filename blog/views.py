from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.utils import timezone
from django.shortcuts import get_object_or_404, render

from core.views import get_page

from .models import BlogCategory, Post


def post_list(request):
    posts = Post.objects.published().select_related("category")
    category = request.GET.get("category", "")
    q = request.GET.get("q", "").strip()
    if category:
        posts = posts.filter(category__slug=category)
    if q:
        posts = posts.filter(Q(title__icontains=q) | Q(content__icontains=q))
    page_obj = Paginator(posts, 9).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    return render(request, "pages/blog/index.html", {
        "page": get_page("blog", "Blog"), "page_obj": page_obj,
        "all_count": Post.objects.published().count(),
        "categories": BlogCategory.objects.annotate(n=Count("posts", filter=Q(posts__is_published=True, posts__published_on__lte=timezone.localdate()))).filter(n__gt=0),
        "category": category, "q": q, "querystring": params.urlencode(),
        "page_range": page_obj.paginator.get_elided_page_range(page_obj.number, on_each_side=1, on_ends=1),
    })


def post_detail(request, slug):
    post = get_object_or_404(Post.objects.published().select_related("category"), slug=slug)
    recent = Post.objects.published().exclude(pk=post.pk)
    more = list(recent.filter(category=post.category)[:3]) if post.category else []
    if len(more) < 3:
        more += list(recent.exclude(pk__in=[p.pk for p in more])[:3 - len(more)])
    return render(request, "pages/blog/detail.html", {
        "page": get_page("blog", "Blog"), "post": post, "more_posts": more,
        "services": post.related_services.filter(is_active=True)[:3],
    })
