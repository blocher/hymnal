from django.contrib.postgres.search import SearchQuery, SearchRank, SearchVector
from django.db.models import Count, Exists, OuterRef, Q

from .models import Hymn, Hymnal, ProjectSettings, Verse


def with_catalog_annotations(queryset=None):
    queryset = queryset or Hymn.objects.all()
    has_lyrics = Verse.objects.filter(hymn=OuterRef("pk"))
    return queryset.select_related("hymnal", "tune").annotate(
        approved_recording_count=Count(
            "recordings",
            filter=Q(recordings__status="Approved"),
            distinct=True,
        ),
        pending_recording_count=Count(
            "recordings",
            filter=Q(recordings__status="Pending"),
            distinct=True,
        ),
        active_claim_count=Count(
            "claims",
            filter=Q(claims__status="Active"),
            distinct=True,
        ),
        has_lyrics_annotation=Exists(has_lyrics),
    )


def apply_explorer_filters(queryset, params):
    query = (params.get("q") or "").strip()
    hymnal = params.get("hymnal")
    recording_status = params.get("recording_status")
    copyright_status = params.get("copyright_status")
    service_music = params.get("service_music")
    has_score = params.get("has_score")
    has_organ = params.get("has_organ")
    has_lyrics = params.get("has_lyrics")
    sort = params.get("sort") or "default"

    if hymnal:
        queryset = queryset.filter(hymnal_id=hymnal)

    if recording_status == "approved":
        queryset = queryset.filter(approved_recording_count__gt=0)
    elif recording_status == "pending":
        queryset = queryset.filter(
            approved_recording_count=0,
            pending_recording_count__gt=0,
        )
    elif recording_status == "needed":
        queryset = queryset.filter(
            approved_recording_count=0,
            pending_recording_count=0,
        )

    if copyright_status == "public_domain":
        queryset = queryset.filter(
            text_copyrighted=False,
            music_copyrighted=False,
        )
    elif copyright_status == "text_copyrighted":
        queryset = queryset.filter(
            text_copyrighted=True,
            music_copyrighted=False,
        )
    elif copyright_status == "music_copyrighted":
        queryset = queryset.filter(
            text_copyrighted=False,
            music_copyrighted=True,
        )
    elif copyright_status == "both_copyrighted":
        queryset = queryset.filter(
            text_copyrighted=True,
            music_copyrighted=True,
        )

    if service_music in {"true", "false"}:
        queryset = queryset.filter(service_music=service_music == "true")

    if has_score == "true":
        queryset = queryset.exclude(score="")
        queryset = queryset.exclude(score__isnull=True)

    if has_organ == "true":
        queryset = queryset.exclude(organ_music="")
        queryset = queryset.exclude(organ_music__isnull=True)

    if has_lyrics == "true":
        queryset = queryset.filter(Q(raw_lyrics__gt="") | Q(has_lyrics_annotation=True))

    if query:
        search_vector = (
            SearchVector("name", weight="A")
            + SearchVector("tune__tune_name", weight="A")
            + SearchVector("raw_lyrics", weight="B")
        )
        search_query = SearchQuery(query)
        queryset = queryset.annotate(
            search=search_vector,
            rank=SearchRank(search_vector, search_query),
        ).filter(search=search_query)

    if query:
        default_ordering = ["-rank", "-service_music", "number", "name"]
    else:
        default_ordering = ["-service_music", "number", "name"]

    if sort == "title_asc":
        return queryset.order_by("name", "number")
    if sort == "title_desc":
        return queryset.order_by("-name", "number")
    if sort == "most_recorded":
        return queryset.order_by(
            "-approved_recording_count",
            "-pending_recording_count",
            "name",
        )
    return queryset.order_by(*default_ordering)


def paginate(queryset, page=1, page_size=24):
    page = max(int(page or 1), 1)
    page_size = min(max(int(page_size or 24), 1), 100)
    total = queryset.count()
    start = (page - 1) * page_size
    end = start + page_size
    return queryset[start:end], {"page": page, "page_size": page_size, "total": total}


def progress_for_queryset(queryset):
    annotated = with_catalog_annotations(queryset)
    total = annotated.count()
    approved = annotated.filter(approved_recording_count__gt=0).count()
    pending = annotated.filter(
        approved_recording_count=0,
        pending_recording_count__gt=0,
    ).count()
    needed = max(total - approved - pending, 0)
    return {
        "total": total,
        "approved": approved,
        "pending_no_approved": pending,
        "needed": needed,
    }


def project_home_payload():
    settings_obj = ProjectSettings.get_solo()
    catalog = with_catalog_annotations(Hymn.objects.all())
    priority = catalog.filter(
        approved_recording_count=0,
        pending_recording_count=0,
    ).order_by("-service_music", "number")[:6]
    recent = catalog.order_by("-created_at")[:6]
    return {
        "settings": settings_obj,
        "global_progress": progress_for_queryset(Hymn.objects.all()),
        "hymnal_progress": [
            {
                "hymnal": hymnal,
                "progress": progress_for_queryset(Hymn.objects.filter(hymnal=hymnal)),
            }
            for hymnal in Hymnal.objects.order_by("order", "name")
        ],
        "priority_hymns": priority,
        "recent_hymns": recent,
    }
