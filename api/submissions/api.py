from typing import List

from django.shortcuts import get_object_or_404
from ninja import File, Router
from ninja.files import UploadedFile

from .models import Choir, Claim, Recording, UserChoir
from .schemas import ChoirCreateSchema, ChoirSchema, ClaimSchema, RecordingSchema

router = Router()


@router.get("/choirs", response=List[ChoirSchema])
def list_choirs(request):
    return Choir.objects.all()


@router.post("/choirs", response=ChoirSchema)
def create_choir(request, data: ChoirCreateSchema):
    # TODO: Geocod.io integration to populate latitude and longitude
    choir = Choir.objects.create(**data.dict())
    if request.user.is_authenticated:
        UserChoir.objects.create(user=request.user, choir=choir, role="Manager")
    return choir


@router.get("/recordings", response=List[RecordingSchema])
def list_recordings(request, hymn_id: str = None):
    qs = Recording.objects.filter(status="Approved")
    if request.user.is_authenticated and request.user.is_admin:
        qs = Recording.objects.all()
    if hymn_id:
        qs = qs.filter(hymn_id=hymn_id)
    return qs


@router.post("/recordings")
def upload_recording(
    request, hymn_id: str, audio_file: UploadedFile = File(...), choir_id: str = None
):
    if not request.user.is_authenticated:
        return {"error": "Authentication required"}
    rec = Recording.objects.create(
        hymn_id=hymn_id, user=request.user, choir_id=choir_id, audio_file=audio_file
    )
    return {"message": "Recording uploaded successfully", "id": str(rec.uuid)}


@router.post("/claims")
def claim_hymn(request, hymn_id: str):
    if not request.user.is_authenticated:
        return {"error": "Authentication required"}
    claim, created = Claim.objects.get_or_create(
        hymn_id=hymn_id, user=request.user, defaults={"status": "Active"}
    )
    if not created:
        return {"message": "You have already claimed this hymn."}
    return {"message": "Hymn claimed successfully", "id": str(claim.uuid)}
