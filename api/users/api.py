from django.conf import settings
from django.contrib.auth import authenticate
from django.contrib.auth import login as django_login
from django.contrib.auth import logout as django_logout
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.shortcuts import get_object_or_404
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from ninja import Router, Schema
from ninja.errors import HttpError

from .models import User

router = Router()


def serialize_user(user: User):
    return {
        "uuid": str(user.uuid),
        "email": user.email,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "is_admin": user.is_admin,
        "email_confirmed": user.email_confirmed,
    }


def require_staff(request):
    if not request.user.is_authenticated or not request.user.is_admin:
        raise HttpError(403, "Admin access required")


class LoginSchema(Schema):
    email: str
    password: str


class RegisterSchema(Schema):
    email: str
    password: str
    first_name: str = ""
    last_name: str = ""


class PasswordResetRequestSchema(Schema):
    email: str


class PasswordResetConfirmSchema(Schema):
    uid: str
    token: str
    new_password: str


class StaffUserUpdateSchema(Schema):
    first_name: str | None = None
    last_name: str | None = None
    is_admin: bool | None = None
    is_staff: bool | None = None
    is_active: bool | None = None
    email_confirmed: bool | None = None


@router.post("/register")
def register(request, data: RegisterSchema):
    if User.objects.filter(email__iexact=data.email).exists():
        raise HttpError(400, "An account with that email already exists")
    user = User.objects.create_user(
        email=data.email,
        password=data.password,
        first_name=data.first_name,
        last_name=data.last_name,
    )
    django_login(request, user)
    return serialize_user(user)


@router.post("/login")
def login(request, data: LoginSchema):
    user = authenticate(request, email=data.email, password=data.password)
    if user is None:
        raise HttpError(401, "Invalid credentials")
    django_login(request, user)
    return serialize_user(user)


@router.post("/logout")
def logout(request):
    django_logout(request)
    return {"message": "Logged out"}


@router.get("/me")
def me(request):
    if not request.user.is_authenticated:
        return {"error": "Not authenticated"}
    return serialize_user(request.user)


@router.post("/password-reset/request")
def password_reset_request(request, data: PasswordResetRequestSchema):
    user = User.objects.filter(email__iexact=data.email).first()
    if user:
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = default_token_generator.make_token(user)
        reset_url = f"{settings.APP_BASE_URL}/password-reset?uid={uid}&token={token}"
        send_mail(
            subject="Reset your Hymnal Recording Library password",
            message=f"Reset your password here: {reset_url}",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
        )
    return {"message": "If that email exists, a reset link has been sent."}


@router.post("/password-reset/confirm")
def password_reset_confirm(request, data: PasswordResetConfirmSchema):
    try:
        user_id = force_str(urlsafe_base64_decode(data.uid))
    except (TypeError, ValueError, OverflowError):
        raise HttpError(400, "Invalid reset link")
    user = get_object_or_404(User, pk=user_id)
    if not default_token_generator.check_token(user, data.token):
        raise HttpError(400, "Invalid reset token")
    user.set_password(data.new_password)
    user.email_confirmed = True
    user.save(update_fields=["password", "email_confirmed", "modified_at"])
    return {"message": "Password reset successful"}


@router.get("/staff/users")
def staff_users(request, q: str = ""):
    require_staff(request)
    queryset = User.objects.all().order_by("email")
    if q:
        queryset = queryset.filter(email__icontains=q)
    return [serialize_user(user) for user in queryset[:250]]


@router.patch("/staff/users/{user_id}")
def update_staff_user(request, user_id: str, data: StaffUserUpdateSchema):
    require_staff(request)
    user = get_object_or_404(User, uuid=user_id)
    updates = data.dict(exclude_unset=True)
    for field, value in updates.items():
        setattr(user, field, value)
    if user.is_admin:
        user.is_staff = True
    user.save()
    return serialize_user(user)
