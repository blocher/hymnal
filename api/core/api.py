from django.db.models import Exists, OuterRef, Q
from django.shortcuts import get_object_or_404
from ninja import Router, Schema
from ninja.errors import HttpError

from .models import FAQ, AboutContent, Hymn, Hymnal, ProjectSettings, Tune
from .serializers import (
    serialize_about_item,
    serialize_faq_item,
    serialize_hymn,
    serialize_hymnal,
    serialize_project_settings,
)
from .services import (
    apply_explorer_filters,
    paginate,
    progress_for_queryset,
    project_home_payload,
    with_catalog_annotations,
)

router = Router()


def require_staff(request):
    if not request.user.is_authenticated or not request.user.is_admin:
        raise HttpError(403, "Admin access required")


class HymnUpdateSchema(Schema):
    name: str | None = None
    number: int | None = None
    service_music: bool | None = None
    hymnal_id: str | None = None
    tune_id: str | None = None
    source_url: str | None = None
    raw_lyrics: str | None = None
    text_information: dict | None = None
    tune_information: dict | None = None
    text_copyrighted: bool | None = None
    music_copyrighted: bool | None = None


class ProjectSettingsSchema(Schema):
    site_name: str | None = None
    hero_title: str | None = None
    hero_body: str | None = None
    allow_upload_public_domain: bool | None = None
    allow_upload_text_copyrighted: bool | None = None
    allow_upload_music_copyrighted: bool | None = None
    allow_upload_both_copyrighted: bool | None = None
    choir_map_latitude: float | None = None
    choir_map_longitude: float | None = None
    choir_map_zoom: float | None = None


class AboutContentInput(Schema):
    content: str
    order: int = 0


class FAQInput(Schema):
    category: str
    question: str
    answer: str
    order: int = 0


@router.get("/site")
def site_payload(request):
    payload = project_home_payload()
    return {
        "settings": serialize_project_settings(payload["settings"]),
        "global_progress": payload["global_progress"],
        "hymnal_progress": [
            {
                "hymnal": serialize_hymnal(item["hymnal"]),
                "progress": item["progress"],
            }
            for item in payload["hymnal_progress"]
        ],
        "priority_hymns": [
            serialize_hymn(hymn, request.user) for hymn in payload["priority_hymns"]
        ],
        "recent_hymns": [
            serialize_hymn(hymn, request.user) for hymn in payload["recent_hymns"]
        ],
    }


@router.get("/hymnals")
def list_hymnals(request):
    copyrighted = Hymn.objects.filter(hymnal=OuterRef("pk")).filter(
        Q(text_copyrighted=True) | Q(music_copyrighted=True)
    )
    hymnals = Hymnal.objects.annotate(
        has_copyright_issues=Exists(copyrighted)
    ).order_by(
        "order",
        "name",
    )
    return [
        {
            **serialize_hymnal(hymnal),
            "has_copyright_issues": hymnal.has_copyright_issues,
        }
        for hymnal in hymnals
    ]


@router.get("/library")
def library(
    request,
    q: str = "",
    hymnal: str = "",
    recording_status: str = "",
    copyright_status: str = "",
    service_music: str = "",
    has_score: str = "",
    has_organ: str = "",
    has_lyrics: str = "",
    sort: str = "default",
    page: int = 1,
    page_size: int = 24,
):
    params = {
        "q": q,
        "hymnal": hymnal,
        "recording_status": recording_status,
        "copyright_status": copyright_status,
        "service_music": service_music,
        "has_score": has_score,
        "has_organ": has_organ,
        "has_lyrics": has_lyrics,
        "sort": sort,
    }
    queryset = with_catalog_annotations(Hymn.objects.all())
    queryset = apply_explorer_filters(queryset, params)
    items, pagination = paginate(queryset, page=page, page_size=page_size)
    settings_obj = ProjectSettings.get_solo()
    return {
        "items": [
            serialize_hymn(hymn, request.user, settings_obj=settings_obj)
            for hymn in items
        ],
        "pagination": pagination,
        "filters": params,
    }


@router.get("/hymns/{hymn_id}")
def get_hymn(request, hymn_id: str):
    hymn = get_object_or_404(
        Hymn.objects.select_related("hymnal", "tune").prefetch_related("verses__lines"),
        uuid=hymn_id,
    )
    if request.user.is_authenticated and request.user.is_admin:
        recordings = hymn.recordings.select_related("user", "choir").all()
    elif request.user.is_authenticated:
        recordings = hymn.recordings.select_related("user", "choir").filter(
            Q(status="Approved") | Q(user=request.user)
        )
    else:
        recordings = hymn.recordings.select_related("user", "choir").filter(
            status="Approved"
        )
    return serialize_hymn(
        hymn,
        request.user,
        settings_obj=ProjectSettings.get_solo(),
        include_detail=True,
        recordings=recordings.order_by("-created_at"),
    )


@router.get("/progress")
def progress(request):
    return {
        "global": progress_for_queryset(Hymn.objects.all()),
        "by_hymnal": [
            {
                "hymnal": serialize_hymnal(hymnal),
                "progress": progress_for_queryset(Hymn.objects.filter(hymnal=hymnal)),
            }
            for hymnal in Hymnal.objects.order_by("order", "name")
        ],
    }


@router.get("/about")
def get_about(request):
    return [
        serialize_about_item(item) for item in AboutContent.objects.order_by("order")
    ]


@router.get("/faq")
def get_faq(request):
    return [serialize_faq_item(item) for item in FAQ.objects.order_by("order")]


@router.get("/staff/settings")
def get_staff_settings(request):
    require_staff(request)
    return serialize_project_settings(ProjectSettings.get_solo())


@router.patch("/staff/settings")
def update_staff_settings(request, data: ProjectSettingsSchema):
    require_staff(request)
    settings_obj = ProjectSettings.get_solo()
    for field, value in data.dict(exclude_unset=True).items():
        setattr(settings_obj, field, value)
    settings_obj.save()
    return serialize_project_settings(settings_obj)


@router.get("/staff/hymns")
def staff_list_hymns(request, q: str = ""):
    require_staff(request)
    queryset = with_catalog_annotations(Hymn.objects.all())
    if q:
        queryset = queryset.filter(
            Q(name__icontains=q) | Q(tune__tune_name__icontains=q)
        )
    queryset = queryset.order_by("hymnal__order", "-service_music", "number")
    return [serialize_hymn(hymn, request.user) for hymn in queryset[:250]]


@router.patch("/staff/hymns/{hymn_id}")
def update_hymn(request, hymn_id: str, data: HymnUpdateSchema):
    require_staff(request)
    hymn = get_object_or_404(Hymn, uuid=hymn_id)
    updates = data.dict(exclude_unset=True)
    tune_id = updates.pop("tune_id", None)
    hymnal_id = updates.pop("hymnal_id", None)
    for field, value in updates.items():
        setattr(hymn, field, value)
    if tune_id is not None:
        hymn.tune = get_object_or_404(Tune, uuid=tune_id) if tune_id else None
    if hymnal_id is not None:
        hymn.hymnal = get_object_or_404(Hymnal, uuid=hymnal_id)
    hymn.save()
    return serialize_hymn(
        hymn, request.user, settings_obj=ProjectSettings.get_solo(), include_detail=True
    )


@router.get("/staff/about")
def staff_about(request):
    require_staff(request)
    return [
        serialize_about_item(item) for item in AboutContent.objects.order_by("order")
    ]


@router.post("/staff/about")
def create_about(request, data: AboutContentInput):
    require_staff(request)
    item = AboutContent.objects.create(**data.dict())
    return serialize_about_item(item)


@router.patch("/staff/about/{item_id}")
def update_about(request, item_id: str, data: AboutContentInput):
    require_staff(request)
    item = get_object_or_404(AboutContent, uuid=item_id)
    for field, value in data.dict().items():
        setattr(item, field, value)
    item.save()
    return serialize_about_item(item)


@router.get("/staff/faq")
def staff_faq(request):
    require_staff(request)
    return [serialize_faq_item(item) for item in FAQ.objects.order_by("order")]


@router.post("/staff/faq")
def create_faq(request, data: FAQInput):
    require_staff(request)
    item = FAQ.objects.create(**data.dict())
    return serialize_faq_item(item)


@router.patch("/staff/faq/{item_id}")
def update_faq(request, item_id: str, data: FAQInput):
    require_staff(request)
    item = get_object_or_404(FAQ, uuid=item_id)
    for field, value in data.dict().items():
        setattr(item, field, value)
    item.save()
    return serialize_faq_item(item)
