import os
import re
import tempfile
import zipfile
from io import BytesIO

import requests
from bs4 import BeautifulSoup
from core.models import Hymn, Hymnal
from django.core.files import File
from django.core.management.base import BaseCommand

HYMNALS_CONFIG = {
    "eh1982": {"url": "https://smallchurchmusic.weebly.com/-hymnal-us-1982.html"},
    "hpec1940": {"url": "https://smallchurchmusic.weebly.com/-hymnal-us-1940.html"},
}


class Command(BaseCommand):
    help = "Imports MP3 organ music from Small Church Music"

    def add_arguments(self, parser):
        parser.add_argument(
            "--hymnal", type=str, choices=["eh1982", "hpec1940", "all"], default="all"
        )
        parser.add_argument("--dry-run", action="store_true")
        parser.add_argument("--overwrite", action="store_true")

    def handle(self, *args, **options):
        target = options["hymnal"]
        self.dry_run = options["dry_run"]
        self.overwrite = options["overwrite"]

        targets = ["eh1982", "hpec1940"] if target == "all" else [target]

        for code in targets:
            self.stdout.write(self.style.NOTICE(f"Importing MP3s for {code}..."))

            # 1. Visit weebly page
            index_url = HYMNALS_CONFIG[code]["url"]
            headers = {"User-Agent": "Mozilla/5.0 (compatible; HymnalRecorderBot/1.0)"}
            response = requests.get(index_url, headers=headers)
            if response.status_code != 200:
                self.stdout.write(self.style.ERROR(f"Failed to fetch {index_url}"))
                continue

            soup = BeautifulSoup(response.text, "html.parser")

            # Find all links that contain 'Organ' text
            organ_links = soup.find_all("a", text=re.compile(r"Organ", re.IGNORECASE))
            self.stdout.write(f"Found {len(organ_links)} organ links for {code}")

            attached_count = 0
            skipped_count = 0
            ambiguous_count = 0
            failed_count = 0

            for a in organ_links:
                href = a.get("href")
                if not href or not href.endswith(".zip"):
                    continue
                if not href.startswith("http"):
                    href = f"https://smallchurchmusic.weebly.com{href}"

                # Try to contextually guess the hymn number/title from previous elements
                # The Weebly site structure varies, but usually the link is in a row or paragraph with the text.
                parent_text = a.parent.text

                # Match e.g., "123 - Amazing Grace" or "S4 - Holy Holy"
                match = re.search(
                    r"([S]?\d+)\s+[-–]?\s+(.*?)(?=\s+Organ)", parent_text, re.IGNORECASE
                )
                if not match:
                    # In some alternate rows, it's just raw text, let's look at the filename
                    # .e.g., /uploads/.../1982-123.zip
                    file_match = re.search(r"(\d+)\.zip", href, re.IGNORECASE)
                    if file_match:
                        raw_num = file_match.group(1)
                        title_guess = ""
                    else:
                        continue
                else:
                    raw_num = match.group(1).strip()
                    title_guess = match.group(2).strip()

                service_music = False
                if raw_num.upper().startswith("S"):
                    service_music = True
                    raw_num = raw_num[1:]

                try:
                    num = int(raw_num)
                except ValueError:
                    continue

                # 3. Match row to a local Hymn
                # We do a loose match on title if there are duplicates like "5/2" on the source
                # but simplest is to match by number first.
                hymn_qs = Hymn.objects.filter(
                    hymnal__name__contains=code[-4:],
                    service_music=service_music,
                    number=num,
                )
                if not hymn_qs.exists():
                    self.stdout.write(
                        self.style.WARNING(f"Skipping {num} - No matching local hymn.")
                    )
                    skipped_count += 1
                    continue

                # If multiple (which shouldn't happen by our unique constraint), get first
                hymn = hymn_qs.first()

                if hymn.organ_music and not self.overwrite:
                    skipped_count += 1
                    continue

                if self.dry_run:
                    self.stdout.write(
                        f"Dry run: Would attach MP3 from {href} to {hymn}"
                    )
                    continue

                # 4. Download ZIP to temporary storage
                try:
                    zip_resp = requests.get(href, stream=True)
                    if zip_resp.status_code != 200:
                        failed_count += 1
                        continue

                    # 5. Extract and select best match
                    with tempfile.TemporaryDirectory() as tmpdirname:
                        zip_path = os.path.join(tmpdirname, "temp.zip")
                        with open(zip_path, "wb") as f:
                            for chunk in zip_resp.iter_content(chunk_size=8192):
                                f.write(chunk)

                        with zipfile.ZipFile(zip_path, "r") as zip_ref:
                            mp3_files = [
                                n
                                for n in zip_ref.namelist()
                                if n.lower().endswith(".mp3")
                            ]

                            if not mp3_files:
                                failed_count += 1
                                continue

                            selected_mp3 = mp3_files[0]
                            if len(mp3_files) > 1:
                                # Apply deterministic rules: match title_guess
                                best_match = None
                                # Remove spaces and lowercase for loose matching
                                clean_title = re.sub(
                                    r"[^a-zA-Z0-9]", "", title_guess.lower()
                                )
                                for name in mp3_files:
                                    clean_name = re.sub(
                                        r"[^a-zA-Z0-9]", "", name.lower()
                                    )
                                    if clean_title and clean_title in clean_name:
                                        best_match = name
                                        break
                                if best_match:
                                    selected_mp3 = best_match
                                else:
                                    # Fallback to tune if tune exists
                                    if hymn.tune:
                                        clean_tune = re.sub(
                                            r"[^a-zA-Z0-9]",
                                            "",
                                            hymn.tune.tune_name.lower(),
                                        )
                                        for name in mp3_files:
                                            clean_name = re.sub(
                                                r"[^a-zA-Z0-9]", "", name.lower()
                                            )
                                            if clean_tune in clean_name:
                                                best_match = name
                                                break
                                    if best_match:
                                        selected_mp3 = best_match
                                    else:
                                        self.stdout.write(
                                            self.style.WARNING(
                                                f"Ambiguous ZIP for {hymn} - {mp3_files}"
                                            )
                                        )
                                        ambiguous_count += 1
                                        continue  # Skip ambiguous without manual intervention

                            # 6. Extract into Memory and Save
                            mp3_data = zip_ref.read(selected_mp3)

                            # Clean up old file if overwriting
                            if hymn.organ_music:
                                hymn.organ_music.delete(save=False)

                            filename = (
                                f"{code}_{hymn.number}_{os.path.basename(selected_mp3)}"
                            )
                            hymn.organ_music.save(
                                filename, File(BytesIO(mp3_data)), save=True
                            )
                            attached_count += 1
                            self.stdout.write(
                                self.style.SUCCESS(f"Attached {filename} to {hymn}")
                            )

                except Exception as e:
                    self.stdout.write(self.style.ERROR(f"Error processing {href}: {e}"))
                    failed_count += 1

            self.stdout.write(
                self.style.SUCCESS(
                    f"Finished {code} MP3 import: "
                    f"{attached_count} attached, {skipped_count} skipped, "
                    f"{ambiguous_count} ambiguous, {failed_count} failures."
                )
            )
