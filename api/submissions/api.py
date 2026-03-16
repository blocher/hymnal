from core.models import Hymn, ProjectSettings
from core.serializers import serialize_hymn, serialize_recording
from django.contrib.auth import get_user_model
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404
from django.utils import timezone
from ninja import File, Form, Router, Schema
from ninja.errors import HttpError
from ninja.files import UploadedFile

from .models import Choir, ChoirInvitation, Claim, Recording, UserChoir
from .serializers import (
    serialize_choir,
    serialize_claim,
    serialize_dashboard,
    serialize_invitation,
)
from .services import ensure_invitation_active, geocode_choir, send_invitation_email

router = Router()
User = get_user_model()


def require_auth(request):
    if not request.user.is_authenticated:
        raise HttpError(401, "Authentication required")


def require_staff(request):
    if not request.user.is_authenticated or not request.user.is_admin:
        raise HttpError(403, "Admin access required")


def require_choir_manager(request, choir):
    if request.user.is_authenticated and request.user.is_admin:
        return
    if not request.user.is_authenticated:
        raise HttpError(401, "Authentication required")
    is_manager = UserChoir.objects.filter(
        user=request.user,
        choir=choir,
        role="Manager",
    ).exists()
    if not is_manager:
        raise HttpError(403, "Choir manager access required")


class ChoirCreateInput(Schema):
    choir_name: str
    organist_name: str | None = None
    director_name: str | None = None
    church_or_organization_name: str | None = None
    street: str | None = None
    city: str | None = None
    state: str | None = None
    zip_code: str | None = None
    description: str | None = None
    url: str | None = None


class ChoirUpdateInput(Schema):
    choir_name: str | None = None
    organist_name: str | None = None
    director_name: str | None = None
    church_or_organization_name: str | None = None
    street: str | None = None
    city: str | None = None
    state: str | None = None
    zip_code: str | None = None
    description: str | None = None
    url: str | None = None


class ChoirInvitationInput(Schema):
    email: str
    role: str = "Member"


class InvitationAcceptInput(Schema):
    first_name: str = ""
    last_name: str = ""
    password: str | None = None


class ClaimUpdateInput(Schema):
    status: str


class RecordingModerationInput(Schema):
    status: str
    internal_notes: str = ""


@router.get("/choirs")
def list_choirs(request):
    choirs = Choir.objects.annotate(
        member_count=Count("members", distinct=True),
        recording_count=Count("recording", distinct=True),
    ).order_by("choir_name")
    return [serialize_choir(choir) for choir in choirs]


@router.post("/choirs")
def create_choir(request, data: ChoirCreateInput):
    require_auth(request)
    payload = data.dict()
    choir = Choir.objects.create(**payload)
    geocoded = geocode_choir(payload)
    if geocoded:
        choir.latitude = geocoded["latitude"]
        choir.longitude = geocoded["longitude"]
        choir.save(update_fields=["latitude", "longitude", "modified_at"])
    UserChoir.objects.get_or_create(
        user=request.user, choir=choir, defaults={"role": "Manager"}
    )
    return serialize_choir(choir)


@router.patch("/choirs/{choir_id}")
def update_choir(request, choir_id: str, data: ChoirUpdateInput):
    choir = get_object_or_404(Choir, uuid=choir_id)
    require_choir_manager(request, choir)
    payload = data.dict(exclude_unset=True)
    geocode_needed = any(
        field in payload and getattr(choir, field) != payload.get(field)
        for field in ("street", "city", "state", "zip_code")
    )
    for field, value in payload.items():
        setattr(choir, field, value)
    if geocode_needed:
        geocoded = geocode_choir(payload)
        if geocoded:
            choir.latitude = geocoded["latitude"]
            choir.longitude = geocoded["longitude"]
    choir.save()
    return serialize_choir(choir)


@router.get("/choirs/{choir_id}/invitations")
def list_choir_invitations(request, choir_id: str):
    choir = get_object_or_404(Choir, uuid=choir_id)
    require_choir_manager(request, choir)
    return [
        serialize_invitation(invite)
        for invite in choir.invitations.order_by("-created_at")
    ]


@router.post("/choirs/{choir_id}/invitations")
def create_choir_invitation(request, choir_id: str, data: ChoirInvitationInput):
    choir = get_object_or_404(Choir, uuid=choir_id)
    require_choir_manager(request, choir)
    invitation = ChoirInvitation.objects.create(
        choir=choir,
        email=data.email,
        role=data.role,
        invited_by=request.user,
    )
    send_invitation_email(invitation)
    return serialize_invitation(invitation)


@router.get("/invitations/{token}")
def get_invitation(request, token: str):
    invitation = get_object_or_404(
        ChoirInvitation.objects.select_related("choir"), token=token
    )
    ensure_invitation_active(invitation)
    return serialize_invitation(invitation)


@router.post("/invitations/{token}/accept")
def accept_invitation(request, token: str, data: InvitationAcceptInput):
    invitation = get_object_or_404(
        ChoirInvitation.objects.select_related("choir"), token=token
    )
    if not ensure_invitation_active(invitation):
        raise HttpError(400, "Invitation is no longer active")

    if request.user.is_authenticated:
        user = request.user
        if user.email.lower() != invitation.email.lower() and not user.is_admin:
            raise HttpError(
                403, "Sign in with the invited email to accept this invitation"
            )
    else:
        existing_user = User.objects.filter(email__iexact=invitation.email).first()
        if existing_user:
            raise HttpError(
                400, "Please sign in with the invited email to accept this invitation"
            )
        if not data.password:
            raise HttpError(400, "A password is required to create your account")
        user = User.objects.create_user(
            email=invitation.email,
            password=data.password,
            first_name=data.first_name,
            last_name=data.last_name,
            email_confirmed=True,
        )

    UserChoir.objects.get_or_create(
        user=user,
        choir=invitation.choir,
        defaults={"role": invitation.role},
    )
    invitation.status = "Accepted"
    invitation.accepted_by = user
    invitation.accepted_at = timezone.now()
    invitation.save(
        update_fields=["status", "accepted_by", "accepted_at", "modified_at"]
    )
    return serialize_invitation(invitation)


@router.get("/claims")
def list_my_claims(request):
    require_auth(request)
    claims = (
        Claim.objects.select_related("hymn__hymnal", "hymn__tune")
        .filter(user=request.user)
        .order_by("-created_at")
    )
    return [serialize_claim(claim, user=request.user) for claim in claims]


@router.post("/claims")
def create_claim(request, hymn_id: str):
    require_auth(request)
    hymn = get_object_or_404(Hymn, uuid=hymn_id)
    claim, created = Claim.objects.get_or_create(
        hymn=hymn,
        user=request.user,
        defaults={"status": "Active"},
    )
    if not created and claim.status != "Active":
        claim.status = "Active"
        claim.save(update_fields=["status", "modified_at"])
    return serialize_claim(claim, user=request.user)


@router.patch("/claims/{claim_id}")
def update_claim(request, claim_id: str, data: ClaimUpdateInput):
    require_auth(request)
    claim = get_object_or_404(Claim, uuid=claim_id, user=request.user)
    claim.status = data.status
    claim.save(update_fields=["status", "modified_at"])
    return serialize_claim(claim, user=request.user)


@router.get("/recordings")
def list_recordings(request, hymn_id: str = "", mine: bool = False):
    queryset = Recording.objects.select_related("user", "choir", "hymn").all()
    if request.user.is_authenticated and request.user.is_admin:
        pass
    elif request.user.is_authenticated and mine:
        queryset = queryset.filter(user=request.user)
    elif request.user.is_authenticated:
        queryset = queryset.filter(Q(status="Approved") | Q(user=request.user))
    else:
        queryset = queryset.filter(status="Approved")

    if hymn_id:
        queryset = queryset.filter(hymn_id=hymn_id)

    return [
        serialize_recording(recording, user=request.user)
        for recording in queryset.order_by("-created_at")
    ]


@router.post("/recordings")
def upload_recording(
    request,
    hymn_id: str = Form(...),
    choir_id: str = Form(None),
    performer_details: str = Form(""),
    release_to_public_domain: bool = Form(False),
    audio_file: UploadedFile = File(...),
):
    require_auth(request)
    hymn = get_object_or_404(Hymn, uuid=hymn_id)
    if not release_to_public_domain:
        raise HttpError(
            400, "You must consent to releasing this recording into the public domain"
        )
    settings_obj = ProjectSettings.get_solo()
    if not settings_obj.uploads_allowed_for(hymn):
        raise HttpError(
            400, "Uploads are currently disabled for this hymn's copyright status"
        )
    recording = Recording.objects.create(
        hymn=hymn,
        user=request.user,
        choir_id=choir_id or None,
        audio_file=audio_file,
        performer_details=performer_details or None,
        release_to_public_domain=True,
        release_confirmed_at=timezone.now(),
    )
    Claim.objects.filter(hymn=hymn, user=request.user, status="Active").update(
        status="Fulfilled"
    )
    return serialize_recording(recording, user=request.user)


@router.post("/recordings/{recording_id}/moderate")
def moderate_recording(request, recording_id: str, data: RecordingModerationInput):
    require_staff(request)
    if data.status not in {"Pending", "Approved", "Rejected"}:
        raise HttpError(400, "Invalid moderation status")
    recording = get_object_or_404(
        Recording.objects.select_related("hymn__hymnal", "hymn__tune", "user", "choir"),
        uuid=recording_id,
    )
    recording.status = data.status
    recording.internal_notes = data.internal_notes
    recording.moderated_at = timezone.now()
    recording.moderated_by = request.user
    recording.save()
    hymn = recording.hymn
    refreshed_hymn = (
        Hymn.objects.select_related("hymnal", "tune")
        .annotate(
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
        )
        .get(uuid=hymn.uuid)
    )
    return {
        "recording": serialize_recording(recording, user=request.user),
        "hymn": serialize_hymn(
            refreshed_hymn, request.user, settings_obj=ProjectSettings.get_solo()
        ),
    }


@router.get("/dashboard")
def dashboard(request):
    require_auth(request)
    payload = {
        "claims": Claim.objects.select_related("hymn__hymnal", "hymn__tune")
        .filter(user=request.user)
        .order_by("-created_at"),
        "recordings": Recording.objects.select_related(
            "hymn__hymnal", "hymn__tune", "choir", "user"
        )
        .filter(user=request.user)
        .order_by("-created_at"),
        "choirs": Choir.objects.filter(members__user=request.user)
        .distinct()
        .order_by("choir_name"),
        "invitations": ChoirInvitation.objects.select_related("choir")
        .filter(email__iexact=request.user.email)
        .order_by("-created_at"),
    }
    return serialize_dashboard(payload, request.user)
