import requests
from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone


def full_choir_address(payload):
    parts = [
        payload.get("street"),
        payload.get("city"),
        payload.get("state"),
        payload.get("zip_code"),
    ]
    return ", ".join([part.strip() for part in parts if part and part.strip()])


def geocode_choir(payload):
    address = full_choir_address(payload)
    if not address or not settings.GEOCODIO_API_KEY:
        return None
    try:
        response = requests.get(
            "https://api.geocod.io/v1.7/geocode",
            params={
                "api_key": settings.GEOCODIO_API_KEY,
                "q": address,
            },
            timeout=10,
        )
        response.raise_for_status()
        data = response.json()
        results = data.get("results") or []
        if not results:
            return None
        location = results[0].get("location") or {}
        lat = location.get("lat")
        lng = location.get("lng")
        if lat is None or lng is None:
            return None
        return {"latitude": lat, "longitude": lng}
    except requests.RequestException:
        return None


def send_invitation_email(invitation):
    accept_url = f"{settings.APP_BASE_URL}/invite/{invitation.token}"
    send_mail(
        subject=f"Join {invitation.choir.choir_name} on Hymnal Recording Library",
        message=(
            f"You were invited to join {invitation.choir.choir_name} as a {invitation.role}.\n\n"
            f"Accept your invitation here: {accept_url}\n\n"
            f"This invitation expires on {invitation.expires_at:%Y-%m-%d %H:%M %Z}."
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[invitation.email],
    )


def ensure_invitation_active(invitation):
    if invitation.status != "Pending":
        return False
    if invitation.expires_at <= timezone.now():
        invitation.status = "Expired"
        invitation.save(update_fields=["status", "modified_at"])
        return False
    return True
