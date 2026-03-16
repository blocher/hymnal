from core.serializers import serialize_hymn, serialize_recording


def serialize_choir(choir):
    return {
        "uuid": str(choir.uuid),
        "choir_name": choir.choir_name,
        "organist_name": choir.organist_name,
        "director_name": choir.director_name,
        "church_or_organization_name": choir.church_or_organization_name,
        "street": choir.street,
        "city": choir.city,
        "state": choir.state,
        "zip_code": choir.zip_code,
        "latitude": choir.latitude,
        "longitude": choir.longitude,
        "description": choir.description,
        "url": choir.url,
        "member_count": getattr(choir, "member_count", None),
        "recording_count": getattr(choir, "recording_count", None),
    }


def serialize_claim(claim, user=None):
    return {
        "uuid": str(claim.uuid),
        "status": claim.status,
        "created_at": claim.created_at.isoformat(),
        "hymn": serialize_hymn(claim.hymn, user=user),
    }


def serialize_invitation(invitation):
    return {
        "uuid": str(invitation.uuid),
        "token": str(invitation.token),
        "email": invitation.email,
        "role": invitation.role,
        "status": invitation.status,
        "expires_at": invitation.expires_at.isoformat(),
        "accepted_at": (
            invitation.accepted_at.isoformat() if invitation.accepted_at else None
        ),
        "choir": serialize_choir(invitation.choir),
    }


def serialize_dashboard(payload, user):
    return {
        "claims": [serialize_claim(claim, user=user) for claim in payload["claims"]],
        "recordings": [
            serialize_recording(recording, user=user)
            for recording in payload["recordings"]
        ],
        "choirs": [serialize_choir(choir) for choir in payload["choirs"]],
        "invitations": [
            serialize_invitation(invitation) for invitation in payload["invitations"]
        ],
    }
