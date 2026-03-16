from core.models import FAQ, AboutContent, Hymn, Hymnal, ProjectSettings, Tune, Verse


def file_url(file_field):
    if not file_field:
        return None
    try:
        return file_field.url
    except ValueError:
        return None


def _annotated_value(instance, attr, fallback):
    value = getattr(instance, attr, None)
    return fallback() if value is None else value


def serialize_hymnal(hymnal: Hymnal):
    return {
        "uuid": str(hymnal.uuid),
        "name": hymnal.name,
        "hymnary_url": hymnal.hymnary_url,
        "order": hymnal.order,
    }


def serialize_tune(tune: Tune | None):
    if not tune:
        return None
    return {"uuid": str(tune.uuid), "tune_name": tune.tune_name}


def serialize_verse(verse: Verse):
    return {
        "uuid": str(verse.uuid),
        "number": verse.number,
        "lines": [
            {"uuid": str(line.uuid), "order": line.order, "text": line.text}
            for line in verse.lines.all().order_by("order")
        ],
    }


def serialize_recording(recording, user=None):
    is_staff = bool(
        getattr(user, "is_authenticated", False) and getattr(user, "is_admin", False)
    )
    return {
        "uuid": str(recording.uuid),
        "status": recording.status,
        "audio_file": file_url(recording.audio_file),
        "internal_notes": (
            recording.internal_notes
            if is_staff or recording.user_id == getattr(user, "uuid", None)
            else None
        ),
        "performer_details": recording.performer_details,
        "release_to_public_domain": recording.release_to_public_domain,
        "created_at": recording.created_at.isoformat(),
        "user": (
            {
                "uuid": str(recording.user.uuid),
                "email": recording.user.email,
            }
            if recording.user
            else None
        ),
        "choir": (
            {
                "uuid": str(recording.choir.uuid),
                "choir_name": recording.choir.choir_name,
                "city": recording.choir.city,
                "state": recording.choir.state,
            }
            if recording.choir
            else None
        ),
        "is_mine": bool(
            getattr(user, "is_authenticated", False)
            and recording.user_id == getattr(user, "uuid", None)
        ),
    }


def hymn_recording_status(hymn):
    approved_count = _annotated_value(
        hymn,
        "approved_recording_count",
        lambda: hymn.recordings.filter(status="Approved").count(),
    )
    pending_count = _annotated_value(
        hymn,
        "pending_recording_count",
        lambda: hymn.recordings.filter(status="Pending").count(),
    )
    if approved_count > 0:
        return "approved"
    if pending_count > 0:
        return "pending"
    return "needed"


def serialize_hymn(
    hymn: Hymn,
    user=None,
    settings_obj: ProjectSettings | None = None,
    include_detail=False,
    recordings=None,
):
    from submissions.models import Claim

    settings_obj = settings_obj or ProjectSettings.get_solo()
    approved_count = _annotated_value(
        hymn,
        "approved_recording_count",
        lambda: hymn.recordings.filter(status="Approved").count(),
    )
    pending_count = _annotated_value(
        hymn,
        "pending_recording_count",
        lambda: hymn.recordings.filter(status="Pending").count(),
    )
    active_claim_count = _annotated_value(
        hymn,
        "active_claim_count",
        lambda: hymn.claims.filter(status="Active").count(),
    )
    status = hymn_recording_status(hymn)
    is_authenticated = bool(getattr(user, "is_authenticated", False))
    user_active_claim = False
    if is_authenticated:
        user_active_claim = Claim.objects.filter(
            hymn=hymn,
            user=user,
            status="Active",
        ).exists()
    data = {
        "uuid": str(hymn.uuid),
        "name": hymn.name,
        "number": hymn.number,
        "display_number": hymn.display_number,
        "service_music": hymn.service_music,
        "recording_status": status,
        "needs_recording": status == "needed",
        "copyright_status": hymn.copyright_status,
        "approved_recording_count": approved_count,
        "pending_recording_count": pending_count,
        "active_claim_count": active_claim_count,
        "can_claim": is_authenticated and not user_active_claim,
        "can_upload": is_authenticated and settings_obj.uploads_allowed_for(hymn),
        "has_score": bool(hymn.score),
        "has_organ": bool(hymn.organ_music),
        "has_lyrics": bool(hymn.raw_lyrics.strip()),
        "score": file_url(hymn.score),
        "organ_music": file_url(hymn.organ_music),
        "raw_lyrics": hymn.raw_lyrics,
        "source_url": hymn.source_url,
        "text_information": hymn.text_information,
        "tune_information": hymn.tune_information,
        "text_copyrighted": hymn.text_copyrighted,
        "music_copyrighted": hymn.music_copyrighted,
        "hymnal": serialize_hymnal(hymn.hymnal),
        "tune": serialize_tune(hymn.tune),
        "created_at": hymn.created_at.isoformat(),
    }
    if include_detail:
        recordings = recordings if recordings is not None else hymn.recordings.all()
        data["verses"] = [
            serialize_verse(verse) for verse in hymn.verses.all().order_by("number")
        ]
        data["recordings"] = [
            serialize_recording(recording, user=user) for recording in recordings
        ]
    return data


def serialize_about_item(item: AboutContent):
    return {"uuid": str(item.uuid), "content": item.content, "order": item.order}


def serialize_faq_item(item: FAQ):
    return {
        "uuid": str(item.uuid),
        "category": item.category,
        "question": item.question,
        "answer": item.answer,
        "order": item.order,
    }


def serialize_project_settings(settings_obj: ProjectSettings):
    return {
        "site_name": settings_obj.site_name,
        "hero_title": settings_obj.hero_title,
        "hero_body": settings_obj.hero_body,
        "upload_policy": {
            "public_domain": settings_obj.allow_upload_public_domain,
            "text_copyrighted": settings_obj.allow_upload_text_copyrighted,
            "music_copyrighted": settings_obj.allow_upload_music_copyrighted,
            "both_copyrighted": settings_obj.allow_upload_both_copyrighted,
        },
        "choir_map": {
            "latitude": settings_obj.choir_map_latitude,
            "longitude": settings_obj.choir_map_longitude,
            "zoom": settings_obj.choir_map_zoom,
        },
    }
