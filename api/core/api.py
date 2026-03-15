from typing import List

from django.db.models import Q
from django.shortcuts import get_object_or_404
from ninja import Router

from .models import FAQ, AboutContent, Hymn, Hymnal
from .schemas import AboutContentSchema, FAQSchema, HymnalSchema, HymnOutSchema

router = Router()


@router.get("/hymns", response=List[HymnOutSchema])
def list_hymns(request, hymnal_id: str = None, search: str = None):
    qs = (
        Hymn.objects.select_related("hymnal", "tune")
        .prefetch_related("verses__lines")
        .all()
    )
    if hymnal_id:
        qs = qs.filter(hymnal_id=hymnal_id)
    if search:
        qs = qs.filter(
            Q(name__icontains=search)
            | Q(tune__tune_name__icontains=search)
            | Q(verses__lines__text__icontains=search)
        ).distinct()
    return qs


@router.get("/hymns/{hymn_id}", response=HymnOutSchema)
def get_hymn(request, hymn_id: str):
    return get_object_or_404(Hymn, uuid=hymn_id)


@router.get("/hymnals", response=List[HymnalSchema])
def list_hymnals(request):
    return Hymnal.objects.all()


@router.get("/about", response=List[AboutContentSchema])
def get_about(request):
    return AboutContent.objects.all()


@router.get("/faq", response=List[FAQSchema])
def get_faq(request):
    return FAQ.objects.all()
