import uuid

from django.db import models
from simple_history.models import HistoricalRecords


class BaseModel(models.Model):
    uuid = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    modified_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Hymnal(BaseModel):
    name = models.CharField(max_length=255)
    hymnary_url = models.URLField(null=True, blank=True)
    order = models.IntegerField(default=0)
    history = HistoricalRecords()

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return self.name


class Tune(BaseModel):
    tune_name = models.CharField(max_length=255)
    history = HistoricalRecords()

    def __str__(self):
        return self.tune_name


class Hymn(BaseModel):
    name = models.CharField(max_length=255)
    number = models.IntegerField()
    service_music = models.BooleanField()
    tune = models.ForeignKey(Tune, null=True, blank=True, on_delete=models.SET_NULL)
    hymnal = models.ForeignKey(Hymnal, on_delete=models.CASCADE)
    source_url = models.URLField(null=True, blank=True)
    score = models.FileField(upload_to="scores/", null=True, blank=True)
    organ_music = models.FileField(upload_to="organ_music/", null=True, blank=True)
    text_information = models.JSONField(default=dict, blank=True)
    tune_information = models.JSONField(default=dict, blank=True)
    text_copyrighted = models.BooleanField(default=False)
    music_copyrighted = models.BooleanField(default=False)

    history = HistoricalRecords()

    class Meta:
        unique_together = ("hymnal", "service_music", "number")
        ordering = ["-service_music", "number"]

    def __str__(self):
        prefix = "S" if self.service_music else ""
        return f"{self.name} ({self.hymnal.name} {prefix}{self.number})"


class Verse(BaseModel):
    number = models.IntegerField()
    hymn = models.ForeignKey(Hymn, on_delete=models.CASCADE, related_name="verses")
    history = HistoricalRecords()

    def __str__(self):
        return f"{self.hymn} - Verse {self.number}"


class VerseLine(BaseModel):
    order = models.IntegerField()
    verse = models.ForeignKey(Verse, on_delete=models.CASCADE, related_name="lines")
    text = models.TextField()
    history = HistoricalRecords()

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return self.text


class AboutContent(BaseModel):
    content = models.TextField()
    order = models.IntegerField(default=0)
    history = HistoricalRecords()

    class Meta:
        ordering = ["order"]


class FAQ(BaseModel):
    category = models.CharField(max_length=100)
    question = models.CharField(max_length=255)
    answer = models.TextField()
    order = models.IntegerField(default=0)
    history = HistoricalRecords()

    class Meta:
        ordering = ["order"]
