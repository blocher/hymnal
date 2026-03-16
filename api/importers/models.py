from core.models import BaseModel, Hymn
from django.db import models


class ImportRun(BaseModel):
    SOURCE_CHOICES = (
        ("hymnary", "Hymnary"),
        ("smallchurchmusic", "Small Church Music"),
    )
    STATUS_CHOICES = (
        ("Running", "Running"),
        ("Completed", "Completed"),
        ("Failed", "Failed"),
    )

    source = models.CharField(max_length=50, choices=SOURCE_CHOICES)
    hymnal_code = models.CharField(max_length=50)
    dry_run = models.BooleanField(default=False)
    overwrite = models.BooleanField(default=False)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="Running")
    summary = models.JSONField(default=dict, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.source}:{self.hymnal_code}:{self.status}"


class ImportIssue(BaseModel):
    ISSUE_CHOICES = (
        ("Failed", "Failed"),
        ("Skipped", "Skipped"),
        ("Ambiguous", "Ambiguous"),
        ("Warning", "Warning"),
    )

    run = models.ForeignKey(ImportRun, on_delete=models.CASCADE, related_name="issues")
    hymn = models.ForeignKey(
        Hymn,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="import_issues",
    )
    issue_type = models.CharField(max_length=20, choices=ISSUE_CHOICES)
    source_url = models.URLField(null=True, blank=True)
    message = models.TextField()
    payload = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"{self.issue_type}: {self.message[:80]}"
