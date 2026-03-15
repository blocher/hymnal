import uuid

from core.models import Hymn
from django.contrib.auth import get_user_model
from django.db import models
from simple_history.models import HistoricalRecords

User = get_user_model()


class BaseModel(models.Model):
    uuid = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    modified_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Choir(BaseModel):
    choir_name = models.CharField(max_length=255)
    organist_name = models.CharField(max_length=255, null=True, blank=True)
    director_name = models.CharField(max_length=255, null=True, blank=True)
    church_or_organization_name = models.CharField(
        max_length=255, null=True, blank=True
    )
    street = models.CharField(max_length=255, null=True, blank=True)
    city = models.CharField(max_length=100, null=True, blank=True)
    state = models.CharField(max_length=100, null=True, blank=True)
    zip_code = models.CharField(max_length=20, null=True, blank=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    url = models.URLField(null=True, blank=True)
    history = HistoricalRecords()

    def __str__(self):
        return self.choir_name


class UserChoir(BaseModel):
    ROLE_CHOICES = (
        ("Manager", "Manager"),
        ("Member", "Member"),
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    choir = models.ForeignKey(Choir, on_delete=models.CASCADE, related_name="members")
    role = models.CharField(max_length=50, choices=ROLE_CHOICES, default="Member")
    history = HistoricalRecords()

    class Meta:
        unique_together = ("user", "choir")


class Recording(BaseModel):
    STATUS_CHOICES = (
        ("Pending", "Pending"),
        ("Approved", "Approved"),
        ("Rejected", "Rejected"),
    )
    hymn = models.ForeignKey(Hymn, on_delete=models.CASCADE, related_name="recordings")
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    choir = models.ForeignKey(Choir, on_delete=models.SET_NULL, null=True, blank=True)
    audio_file = models.FileField(upload_to="recordings/")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="Pending")
    internal_notes = models.TextField(null=True, blank=True)
    history = HistoricalRecords()

    def __str__(self):
        if self.user:
            return f"{self.hymn} - {self.user.email} [{self.status}]"
        return f"{self.hymn} - [Deleted User] [{self.status}]"


class Claim(BaseModel):
    STATUS_CHOICES = (
        ("Active", "Active"),
        ("Fulfilled", "Fulfilled"),
        ("Expired", "Expired"),
    )
    hymn = models.ForeignKey(Hymn, on_delete=models.CASCADE, related_name="claims")
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="Active")
    history = HistoricalRecords()

    def __str__(self):
        return f"Claim: {self.hymn} by {self.user.email}"
