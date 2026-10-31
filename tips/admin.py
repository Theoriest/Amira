from django.contrib import admin

from .models import Tip


@admin.register(Tip)
class TipAdmin(admin.ModelAdmin):
    list_display = ("reference_code", "subject", "category", "urgency", "status", "is_anonymous", "created_at")
    list_filter = ("status", "urgency", "category", "is_anonymous", "created_at")
    search_fields = ("reference_code", "subject", "message")
    readonly_fields = ("id", "reference_code", "created_at", "updated_at", "is_anonymous")
    list_select_related = ("handled_by", "related_article")
    date_hierarchy = "created_at"
    fieldsets = (
        ("Tip", {"fields": ("reference_code", "subject", "message", "category", "urgency", "attachment")}),
        ("Source contact", {"fields": ("is_anonymous", "contact_method", "contact_detail")}),
        ("Newsroom", {"fields": ("status", "status_note", "handled_by", "related_article")}),
        ("Meta", {"fields": ("id", "created_at", "updated_at")}),
    )
