from django.contrib import admin

from .models import Article, Category, Comment


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "status", "visibility", "created_at")
    list_filter = ("status", "visibility", "categories", "created_at")
    search_fields = ("title", "content", "description")
    prepopulated_fields = {"slug": ("title",)}
    filter_horizontal = ("categories",)
    date_hierarchy = "created_at"
    autocomplete_fields = ("author",)
    list_select_related = ("author",)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name",)


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("user", "article", "created_at")
    search_fields = ("content",)
    list_select_related = ("user", "article")
    date_hierarchy = "created_at"
