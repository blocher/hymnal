from datetime import datetime
from typing import List, Optional

from ninja import ModelSchema, Schema

from .models import Choir, Claim, Recording, UserChoir


class ChoirSchema(ModelSchema):
    class Meta:
        model = Choir
        fields = [
            "uuid",
            "choir_name",
            "organist_name",
            "director_name",
            "church_or_organization_name",
            "street",
            "city",
            "state",
            "zip_code",
            "latitude",
            "longitude",
            "description",
            "url",
        ]


class ChoirCreateSchema(Schema):
    choir_name: str
    organist_name: Optional[str] = None
    director_name: Optional[str] = None
    church_or_organization_name: Optional[str] = None
    street: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None
    description: Optional[str] = None
    url: Optional[str] = None


class RecordingSchema(ModelSchema):
    hymn_id: str
    user_id: Optional[str]
    choir_id: Optional[str]

    class Meta:
        model = Recording
        fields = ["uuid", "status", "audio_file", "internal_notes"]


class ClaimSchema(ModelSchema):
    hymn_id: str

    class Meta:
        model = Claim
        fields = ["uuid", "status"]
