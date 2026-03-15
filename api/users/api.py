from django.contrib.auth import authenticate
from django.contrib.auth import login as django_login
from django.contrib.auth import logout as django_logout
from ninja import Router, Schema

router = Router()


class LoginSchema(Schema):
    email: str
    password: str


@router.post("/login")
def login(request, data: LoginSchema):
    user = authenticate(request, email=data.email, password=data.password)
    if user is not None:
        django_login(request, user)
        return {"email": user.email, "id": str(user.uuid), "is_admin": user.is_admin}
    return {"error": "Invalid credentials"}


@router.post("/logout")
def logout(request):
    django_logout(request)
    return {"message": "Logged out"}


@router.get("/me")
def me(request):
    if request.user.is_authenticated:
        return {
            "email": request.user.email,
            "id": str(request.user.uuid),
            "is_admin": getattr(request.user, "is_admin", False),
        }
    return {"error": "Not authenticated"}
