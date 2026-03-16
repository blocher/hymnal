from django.contrib import admin

from .models import (
    FAQ,
    AboutContent,
    Hymn,
    Hymnal,
    ProjectSettings,
    Tune,
    Verse,
    VerseLine,
)


class VerseLineInline(admin.TabularInline):
    model = VerseLine
    extra = 0


class VerseInline(admin.StackedInline):
    model = Verse
    extra = 0
    show_change_link = True


@admin.register(Hymnal)
class HymnalAdmin(admin.ModelAdmin):
    list_display = ("name", "order", "hymnary_url")
    list_editable = ("order",)
    search_fields = ("name",)


@admin.register(Tune)
class TuneAdmin(admin.ModelAdmin):
    search_fields = ("tune_name",)


@admin.register(Hymn)
class HymnAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "hymnal",
        "number",
        "service_music",
        "text_copyrighted",
        "music_copyrighted",
    )
    list_filter = (
        "hymnal",
        "service_music",
        "text_copyrighted",
        "music_copyrighted",
    )
    search_fields = ("name", "tune__tune_name", "raw_lyrics")
    autocomplete_fields = ("tune", "hymnal")
    inlines = (VerseInline,)


@admin.register(Verse)
class VerseAdmin(admin.ModelAdmin):
    list_display = ("hymn", "number")
    search_fields = ("hymn__name",)
    autocomplete_fields = ("hymn",)
    inlines = (VerseLineInline,)


@admin.register(VerseLine)
class VerseLineAdmin(admin.ModelAdmin):
    list_display = ("verse", "order", "text")
    search_fields = ("text", "verse__hymn__name")
    autocomplete_fields = ("verse",)


@admin.register(AboutContent)
class AboutContentAdmin(admin.ModelAdmin):
    list_display = ("content", "order")
    list_editable = ("order",)


@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    list_display = ("category", "question", "order")
    list_filter = ("category",)
    list_editable = ("order",)
    search_fields = ("question", "answer")


@admin.register(ProjectSettings)
class ProjectSettingsAdmin(admin.ModelAdmin):
    list_display = (
        "site_name",
        "allow_upload_public_domain",
        "allow_upload_text_copyrighted",
        "allow_upload_music_copyrighted",
        "allow_upload_both_copyrighted",
    )
