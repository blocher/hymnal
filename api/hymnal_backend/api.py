from ninja import NinjaAPI

api = NinjaAPI(title="Hymnal Recording Library API", csrf=False)

api.add_router("/users/", "users.api.router")
api.add_router("/core/", "core.api.router")
api.add_router("/submissions/", "submissions.api.router")
