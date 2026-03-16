from typing import List, Optional
from uuid import UUID

from ninja import ModelSchema, Schema

from .models import FAQ, AboutContent, Hymn, Hymnal, Tune, Verse, VerseLine


class HymnalSchema(ModelSchema):
    class Meta:
        model = Hymnal
        fields = ["uuid", "name", "hymnary_url", "order"]


class HymnalWithCopyrightSchema(Schema):
    """Hymnal with copyright status; has_copyright_issues comes from queryset annotation."""

    uuid: UUID
    name: str
    hymnary_url: Optional[str] = None
    order: int = 0
    has_copyright_issues: bool = False


class TuneSchema(ModelSchema):
    class Meta:
        model = Tune
        fields = ["uuid", "tune_name"]


class VerseLineSchema(ModelSchema):
    class Meta:
        model = VerseLine
        fields = ["uuid", "order", "text"]


class VerseSchema(ModelSchema):
    lines: List[VerseLineSchema]

    class Meta:
        model = Verse
        fields = ["uuid", "number"]


class HymnOutSchema(ModelSchema):
    hymnal: HymnalSchema
    tune: Optional[TuneSchema]
    verses: List[VerseSchema]

    class Meta:
        model = Hymn
        fields = [
            "uuid",
            "name",
            "number",
            "service_music",
            "source_url",
            "score",
            "organ_music",
            "text_information",
            "tune_information",
            "text_copyrighted",
            "music_copyrighted",
        ]


class AboutContentSchema(ModelSchema):
    class Meta:
        model = AboutContent
        fields = ["uuid", "content", "order"]


class FAQSchema(ModelSchema):
    class Meta:
        model = FAQ
        fields = ["uuid", "category", "question", "answer", "order"]
