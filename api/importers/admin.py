from django.contrib import admin

from .models import ImportIssue, ImportRun


class ImportIssueInline(admin.TabularInline):
    model = ImportIssue
    extra = 0
    readonly_fields = ("issue_type", "source_url", "message", "payload")
    can_delete = False


@admin.register(ImportRun)
class ImportRunAdmin(admin.ModelAdmin):
    list_display = (
        "source",
        "hymnal_code",
        "status",
        "dry_run",
        "overwrite",
        "created_at",
        "completed_at",
    )
    list_filter = ("source", "status", "dry_run", "overwrite", "hymnal_code")
    search_fields = ("hymnal_code",)
    inlines = (ImportIssueInline,)


@admin.register(ImportIssue)
class ImportIssueAdmin(admin.ModelAdmin):
    list_display = ("run", "issue_type", "hymn", "source_url", "created_at")
    list_filter = ("issue_type", "run__source")
    search_fields = ("message", "source_url", "hymn__name")
    autocomplete_fields = ("run", "hymn")
