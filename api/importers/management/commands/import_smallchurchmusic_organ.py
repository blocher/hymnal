from django.core.management.base import BaseCommand
from importers.services import SMALL_CHURCH_MUSIC_CONFIG, SmallChurchMusicImporter


class Command(BaseCommand):
    help = "Imports organ accompaniment MP3s from Small Church Music"

    def add_arguments(self, parser):
        parser.add_argument(
            "--hymnal",
            type=str,
            choices=[*SMALL_CHURCH_MUSIC_CONFIG.keys(), "all"],
            default="all",
        )
        parser.add_argument("--dry-run", action="store_true")
        parser.add_argument("--overwrite", action="store_true")

    def handle(self, *args, **options):
        codes = (
            list(SMALL_CHURCH_MUSIC_CONFIG.keys())
            if options["hymnal"] == "all"
            else [options["hymnal"]]
        )
        importer = SmallChurchMusicImporter(
            stdout=self.stdout,
            dry_run=options["dry_run"],
            overwrite=options["overwrite"],
        )
        for code in codes:
            summary = importer.run(code)
            self.stdout.write(self.style.SUCCESS(f"{code}: {summary}"))
