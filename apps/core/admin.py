from django.contrib import admin

from .models import MemorialMergeRecord, MemorialProfile, Tribute


class TributeInline(admin.TabularInline):
    model = Tribute
    extra = 0
    readonly_fields = ("author_did", "author_name", "created_at")


@admin.register(MemorialProfile)
class MemorialProfileAdmin(admin.ModelAdmin):
    list_display = (
        "full_name",
        "slug",
        "custodianship_type",
        "is_locked",
        "geographic_scope",
        "created_at",
    )
    list_filter = ("custodianship_type", "is_locked", "geographic_scope")
    search_fields = ("first_name", "last_name", "slug", "creator_did")
    prepopulated_fields = {"slug": ("last_name", "first_name")}
    readonly_fields = ("created_at", "updated_at")
    inlines = [TributeInline]


@admin.register(Tribute)
class TributeAdmin(admin.ModelAdmin):
    list_display = ("memorial", "author_name", "tribute_type", "is_pinned", "is_hidden", "created_at")
    list_filter = ("tribute_type", "is_pinned", "is_hidden")
    search_fields = ("author_name", "content")


@admin.register(MemorialMergeRecord)
class MemorialMergeRecordAdmin(admin.ModelAdmin):
    list_display = ("target_memorial", "source_memorial_id", "merged_by_did", "merged_at")
    readonly_fields = ("merged_at",)
