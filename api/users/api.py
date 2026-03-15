from ninja import Router

router = Router()


@router.get("/me")
def me(request):
    if request.user.is_authenticated:
        return {"email": request.user.email, "id": str(request.user.uuid)}
    return {"error": "Not authenticated"}
