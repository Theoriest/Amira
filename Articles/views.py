"""
Views for Amira's public reading experience and the journalist's composer.

This replaces the legacy security-portal views (which referenced a `user_type`
field and `soc`/`non_soc` roles that no longer exist) with role logic that
matches the current CustomUser model (`user_role` / `is_content_creator`).
"""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.text import slugify
from django.views.decorators.http import require_POST

from .forms import ArticleForm, CommentForm
from .models import Article, Category, Comment

OPINION_SLUG = "opinion"


def _published():
    return Article.objects.filter(status="published", visibility="public").select_related("author")


# --------------------------------------------------------------------------- #
#  Public pages
# --------------------------------------------------------------------------- #
def home(request):
    """Landing page: a featured story, the latest reporting, and opinion."""
    published = _published().prefetch_related("categories").order_by("-created_at")
    featured = published.first()
    opinion = published.filter(categories__slug=OPINION_SLUG).exclude(
        pk=getattr(featured, "pk", None)
    )[:3]
    latest = published.exclude(pk=getattr(featured, "pk", None))[:6]
    return render(request, "home.html", {
        "featured": featured,
        "latest": latest,
        "opinion": opinion,
        "categories": Category.objects.all()[:8],
    })


def about(request):
    return render(request, "articles/about.html")


def article_list(request):
    articles = _published().prefetch_related("categories").order_by("-created_at")

    query = request.GET.get("q", "").strip()
    if query:
        articles = articles.filter(Q(title__icontains=query) | Q(content__icontains=query) | Q(description__icontains=query))

    category_slug = request.GET.get("category", "").strip()
    active_category = None
    if category_slug:
        active_category = Category.objects.filter(slug=category_slug).first()
        if active_category:
            articles = articles.filter(categories=active_category)

    paginator = Paginator(articles, 9)
    page = paginator.get_page(request.GET.get("page"))
    return render(request, "articles/article_list.html", {
        "page_obj": page,
        "categories": Category.objects.all(),
        "query": query,
        "active_category": active_category,
    })


def article_detail(request, slug):
    article = get_object_or_404(
        Article.objects.select_related("author").prefetch_related("categories"),
        slug=slug, status="published",
    )
    comments = article.comments.select_related("user").order_by("-created_at")

    if request.method == "POST":
        if not request.user.is_authenticated:
            messages.error(request, "Please sign in to join the conversation.")
            return redirect(f"{request.path}")
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.article = article
            comment.user = request.user
            comment.save()
            messages.success(request, "Your comment has been posted.")
            return redirect("articles:article_detail", slug=article.slug)
    else:
        form = CommentForm()

    related = _published().filter(categories__in=article.categories.all()).exclude(pk=article.pk).distinct()[:3]
    return render(request, "articles/article_detail.html", {
        "article": article,
        "comments": comments,
        "form": form,
        "related": related,
    })


def article_by_category(request, category_slug):
    category = get_object_or_404(Category, slug=category_slug)
    articles = _published().filter(categories=category).prefetch_related("categories").order_by("-created_at")
    paginator = Paginator(articles, 9)
    page = paginator.get_page(request.GET.get("page"))
    return render(request, "articles/article_list.html", {
        "page_obj": page,
        "categories": Category.objects.all(),
        "active_category": category,
    })


def article_search(request):
    return redirect(f"{request.build_absolute_uri('/articles/')}?q={request.GET.get('q', '')}")


# --------------------------------------------------------------------------- #
#  Composer (content creators only)
# --------------------------------------------------------------------------- #
@login_required
def write_article(request):
    if not request.user.is_content_creator():
        messages.error(request, "Only journalists and editors can publish stories.")
        return redirect("articles:article_list")

    if request.method == "POST":
        form = ArticleForm(request.POST, request.FILES)
        if form.is_valid():
            article = form.save(commit=False)
            article.author = request.user
            article.save()
            form.save_m2m()
            messages.success(request, "Your story has been saved.")
            return redirect("articles:article_detail", slug=article.slug)
    else:
        form = ArticleForm()
    return render(request, "articles/write_article.html", {"form": form, "mode": "new"})


@login_required
def edit_article(request, slug):
    article = get_object_or_404(Article, slug=slug)
    if article.author != request.user and not request.user.is_admin_user():
        messages.error(request, "You can only edit your own stories.")
        return redirect("articles:article_detail", slug=article.slug)

    if request.method == "POST":
        form = ArticleForm(request.POST, request.FILES, instance=article)
        if form.is_valid():
            form.save()
            messages.success(request, "Your story has been updated.")
            return redirect("articles:article_detail", slug=article.slug)
    else:
        form = ArticleForm(instance=article)
    return render(request, "articles/write_article.html", {"form": form, "mode": "edit", "article": article})


@login_required
@require_POST
def add_category(request):
    """Create a category (editors/admins only). Returns JSON for AJAX callers."""
    if not (request.user.is_editor() or request.user.is_admin_user()):
        return JsonResponse({"success": False, "error": "Only editors can create categories."}, status=403)

    name = request.POST.get("category_name", "").strip()
    if not name:
        return JsonResponse({"success": False, "error": "Category name is required."}, status=400)

    category = Category.objects.filter(name__iexact=name).first()
    created = False
    if category is None:
        category = Category.objects.create(name=name, slug=slugify(name))
        created = True
    return JsonResponse({
        "success": True,
        "category_id": category.id,
        "category_name": category.name,
        "created": created,
    })


# --------------------------------------------------------------------------- #
#  Error handlers
# --------------------------------------------------------------------------- #
def error_404(request, exception):
    return render(request, "404.html", status=404)


def error_500(request):
    return render(request, "500.html", status=500)
