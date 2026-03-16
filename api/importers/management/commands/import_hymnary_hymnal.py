from django.core.management.base import BaseCommand
from importers.services import HYMNARY_CONFIG, HymnaryImporter


class Command(BaseCommand):
    help = "Imports metadata, lyrics, and page scans from Hymnary.org"

    def add_arguments(self, parser):
        parser.add_argument(
            "--hymnal",
            type=str,
            choices=[*HYMNARY_CONFIG.keys(), "all"],
            default="all",
        )
        parser.add_argument("--dry-run", action="store_true")
        parser.add_argument("--overwrite", action="store_true")
        parser.add_argument("--skip-service-music", action="store_true")

    def handle(self, *args, **options):
        codes = (
            list(HYMNARY_CONFIG.keys())
            if options["hymnal"] == "all"
            else [options["hymnal"]]
        )
        importer = HymnaryImporter(
            stdout=self.stdout,
            dry_run=options["dry_run"],
            overwrite=options["overwrite"],
            skip_service_music=options["skip_service_music"],
        )
        for code in codes:
            summary = importer.run(code)
            self.stdout.write(self.style.SUCCESS(f"{code}: {summary}"))
