from ninja import NinjaAPI

api = NinjaAPI(title="Hymnal Recording Library API")

api.add_router("/users/", "users.api.router")
api.add_router("/core/", "core.api.router")
api.add_router("/submissions/", "submissions.api.router")
api.add_router("/importers/", "importers.api.router")
