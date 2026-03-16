from core.models import Hymn, Hymnal, ProjectSettings, Tune
from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from submissions.models import Recording

User = get_user_model()


class CoreApiTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.hymnal = Hymnal.objects.create(name="The Hymnal 1982", order=0)
        self.tune = Tune.objects.create(tune_name="Nettleton")
        self.user = User.objects.create_user(
            email="singer@example.com", password="secret"
        )
        ProjectSettings.get_solo()

        self.needed_hymn = Hymn.objects.create(
            name="Come, Thou Fount",
            number=1,
            service_music=False,
            hymnal=self.hymnal,
            tune=self.tune,
            raw_lyrics="Come, Thou Fount of every blessing",
        )
        self.pending_hymn = Hymn.objects.create(
            name="Holy God, We Praise Thy Name",
            number=2,
            service_music=False,
            hymnal=self.hymnal,
            tune=self.tune,
            text_copyrighted=True,
            raw_lyrics="Holy God, we praise Thy Name",
        )
        self.approved_hymn = Hymn.objects.create(
            name="Praise to the Lord",
            number=3,
            service_music=True,
            hymnal=self.hymnal,
            tune=self.tune,
            music_copyrighted=True,
            raw_lyrics="Praise to the Lord, the Almighty",
        )
        Recording.objects.create(
            hymn=self.pending_hymn,
            user=self.user,
            audio_file="recordings/pending.mp3",
            status="Pending",
            release_to_public_domain=True,
        )
        Recording.objects.create(
            hymn=self.approved_hymn,
            user=self.user,
            audio_file="recordings/approved.mp3",
            status="Approved",
            release_to_public_domain=True,
        )

    def test_library_filters_and_search(self):
        response = self.client.get(
            "/api/core/library",
            {
                "recording_status": "needed",
                "has_lyrics": "true",
                "q": "every blessing",
            },
        )
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["pagination"]["total"], 1)
        self.assertEqual(payload["items"][0]["uuid"], str(self.needed_hymn.uuid))

    def test_progress_endpoint_uses_exclusive_buckets(self):
        response = self.client.get("/api/core/progress")
        self.assertEqual(response.status_code, 200)
        progress = response.json()["global"]
        self.assertEqual(progress["total"], 3)
        self.assertEqual(progress["approved"], 1)
        self.assertEqual(progress["pending_no_approved"], 1)
        self.assertEqual(progress["needed"], 1)
