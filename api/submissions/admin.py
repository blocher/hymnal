from django.contrib import admin

from .models import Choir, ChoirInvitation, Claim, Recording, UserChoir


@admin.register(Choir)
class ChoirAdmin(admin.ModelAdmin):
    list_display = ("choir_name", "city", "state", "latitude", "longitude")
    search_fields = (
        "choir_name",
        "church_or_organization_name",
        "city",
        "state",
        "zip_code",
    )


@admin.register(UserChoir)
class UserChoirAdmin(admin.ModelAdmin):
    list_display = ("user", "choir", "role")
    list_filter = ("role",)
    autocomplete_fields = ("user", "choir")


@admin.register(ChoirInvitation)
class ChoirInvitationAdmin(admin.ModelAdmin):
    list_display = ("email", "choir", "role", "status", "expires_at", "accepted_at")
    list_filter = ("status", "role")
    search_fields = ("email", "choir__choir_name")
    autocomplete_fields = ("choir", "invited_by", "accepted_by")


@admin.register(Claim)
class ClaimAdmin(admin.ModelAdmin):
    list_display = ("hymn", "user", "status", "created_at")
    list_filter = ("status",)
    search_fields = ("hymn__name", "user__email")
    autocomplete_fields = ("hymn", "user")


@admin.register(Recording)
class RecordingAdmin(admin.ModelAdmin):
    list_display = (
        "hymn",
        "user",
        "choir",
        "status",
        "release_to_public_domain",
        "moderated_at",
    )
    list_filter = ("status", "release_to_public_domain")
    search_fields = ("hymn__name", "user__email", "choir__choir_name")
    autocomplete_fields = ("hymn", "user", "choir", "moderated_by")
