from bs4 import BeautifulSoup
from core.models import Hymn, Hymnal, Tune
from django.test import TestCase
from importers.services.hymnary import HymnaryImporter
from importers.services.smallchurchmusic import SmallChurchMusicImporter


class ImporterServiceTests(TestCase):
    def test_hymnary_lyrics_extraction_preserves_raw_lyrics_and_structure(self):
        importer = HymnaryImporter(dry_run=True)
        soup = BeautifulSoup(
            """
            <div id="text">
              <p>1. First line<br/>Second line</p>
              <p>2. Third line<br/>Fourth line</p>
            </div>
            """,
            "html.parser",
        )

        raw_lyrics, verses = importer.extract_lyrics(soup)

        self.assertIn("First line", raw_lyrics)
        self.assertEqual(len(verses), 2)
        self.assertEqual(verses[0][1][0], "First line")

    def test_small_church_music_mp3_selection_prefers_title_match(self):
        hymnal = Hymnal.objects.create(name="The Hymnal 1982", order=0)
        tune = Tune.objects.create(tune_name="Nettleton")
        hymn = Hymn.objects.create(
            name="Come, Thou Fount",
            number=1,
            service_music=False,
            hymnal=hymnal,
            tune=tune,
        )
        importer = SmallChurchMusicImporter(dry_run=True)

        selected = importer.select_mp3(
            ["random.mp3", "come_thou_fount_reference.mp3", "nettleton_alt.mp3"],
            hymn,
            "Come, Thou Fount",
            "Come, Thou Fount Organ",
        )

        self.assertEqual(selected, "come_thou_fount_reference.mp3")
