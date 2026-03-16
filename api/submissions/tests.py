import json

from core.models import Hymn, Hymnal, ProjectSettings
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase
from submissions.models import Choir, ChoirInvitation, Claim, UserChoir

User = get_user_model()


class SubmissionApiTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            email="submitter@example.com", password="secret"
        )
        self.hymnal = Hymnal.objects.create(name="The Hymnal 1940", order=1)
        self.hymn = Hymn.objects.create(
            name="Sample Hymn",
            number=12,
            service_music=False,
            hymnal=self.hymnal,
        )
        self.copyrighted_hymn = Hymn.objects.create(
            name="Restricted Hymn",
            number=15,
            service_music=False,
            hymnal=self.hymnal,
            text_copyrighted=True,
        )
        self.settings = ProjectSettings.get_solo()

    def test_upload_requires_consent_and_respects_upload_policy(self):
        self.client.force_login(self.user)

        no_consent = self.client.post(
            "/api/submissions/recordings",
            {
                "hymn_id": str(self.hymn.uuid),
                "release_to_public_domain": "false",
                "audio_file": SimpleUploadedFile(
                    "test.mp3", b"audio", content_type="audio/mpeg"
                ),
            },
        )
        self.assertEqual(no_consent.status_code, 400)

        blocked = self.client.post(
            "/api/submissions/recordings",
            {
                "hymn_id": str(self.copyrighted_hymn.uuid),
                "release_to_public_domain": "true",
                "audio_file": SimpleUploadedFile(
                    "test.mp3", b"audio", content_type="audio/mpeg"
                ),
            },
        )
        self.assertEqual(blocked.status_code, 400)

        Claim.objects.create(hymn=self.hymn, user=self.user, status="Active")
        allowed = self.client.post(
            "/api/submissions/recordings",
            {
                "hymn_id": str(self.hymn.uuid),
                "release_to_public_domain": "true",
                "audio_file": SimpleUploadedFile(
                    "ok.mp3", b"audio", content_type="audio/mpeg"
                ),
            },
        )
        self.assertEqual(allowed.status_code, 200)
        self.assertFalse(
            Claim.objects.filter(
                hymn=self.hymn, user=self.user, status="Active"
            ).exists()
        )
        self.assertTrue(
            Claim.objects.filter(
                hymn=self.hymn, user=self.user, status="Fulfilled"
            ).exists()
        )

    def test_invitation_acceptance_creates_membership(self):
        choir = Choir.objects.create(choir_name="Parish Choir")
        inviter = User.objects.create_user(
            email="manager@example.com", password="secret"
        )
        UserChoir.objects.create(user=inviter, choir=choir, role="Manager")
        invitation = ChoirInvitation.objects.create(
            choir=choir,
            email="invitee@example.com",
            invited_by=inviter,
            role="Member",
        )

        response = self.client.post(
            f"/api/submissions/invitations/{invitation.token}/accept",
            json.dumps(
                {
                    "first_name": "New",
                    "last_name": "Singer",
                    "password": "secret123",
                }
            ),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        invited_user = User.objects.get(email="invitee@example.com")
        self.assertTrue(
            UserChoir.objects.filter(user=invited_user, choir=choir).exists()
        )
        invitation.refresh_from_db()
        self.assertEqual(invitation.status, "Accepted")
