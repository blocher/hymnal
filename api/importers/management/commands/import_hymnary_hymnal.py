import re
import time
from io import BytesIO

import requests
from bs4 import BeautifulSoup
from core.models import Hymn, Hymnal, Tune, Verse, VerseLine
from django.core.files import File
from django.core.management.base import BaseCommand
from django.db import transaction

HYMNALS_CONFIG = {
    "eh1982": {"url": "https://hymnary.org/hymnal/EH1982", "name": "The Hymnal 1982"},
    "hpec1940": {
        "url": "https://hymnary.org/hymnal/HPEC1940",
        "name": "The Hymnal 1940",
    },
}


class Command(BaseCommand):
    help = "Imports metadata and page scans from Hymnary.org"

    def add_arguments(self, parser):
        parser.add_argument(
            "--hymnal",
            type=str,
            choices=["eh1982", "hpec1940", "all"],
            default="all",
            help="Target hymnal",
        )
        parser.add_argument(
            "--dry-run", action="store_true", help="Run without modifying database"
        )
        parser.add_argument(
            "--overwrite", action="store_true", help="Overwrite existing data"
        )

    def handle(self, *args, **options):
        target = options["hymnal"]
        self.dry_run = options["dry_run"]
        self.overwrite = options["overwrite"]

        targets = ["eh1982", "hpec1940"] if target == "all" else [target]

        for code in targets:
            self.stdout.write(self.style.NOTICE(f"Importing {code}..."))
            hymnal_data = HYMNALS_CONFIG[code]
            if not self.dry_run:
                hymnal, _ = Hymnal.objects.get_or_create(
                    name=hymnal_data["name"],
                    defaults={"hymnary_url": hymnal_data["url"]},
                )

            hymn_links = []
            next_url = hymnal_data["url"]
            headers = {"User-Agent": "Mozilla/5.0 (compatible; HymnalRecorderBot/1.0)"}

            while next_url:
                self.stdout.write(f"Fetching index page: {next_url}")
                response = requests.get(next_url, headers=headers)
                if response.status_code != 200:
                    self.stdout.write(self.style.ERROR(f"Failed to fetch {next_url}"))
                    break

                soup = BeautifulSoup(response.text, "html.parser")
                for a in soup.find_all("a", href=True):
                    href = a["href"].split("#")[0]  # Strip fragments
                    if f"/hymn/{code.upper()}" in href and "/page/" not in href:
                        if not href.startswith("http"):
                            href = f"https://hymnary.org{href}"
                        hymn_links.append(href)

                pager = soup.select_one(".pager-next a")
                if pager and pager.get("href"):
                    href = pager["href"]
                    next_url = (
                        f"https://hymnary.org{href}"
                        if not href.startswith("http")
                        else href
                    )
                else:
                    break

            # Deduplicate while preserving order length
            hymn_links = list(dict.fromkeys(hymn_links))
            self.stdout.write(
                self.style.SUCCESS(f"Found {len(hymn_links)} hymns for {code}")
            )

            created_count = 0
            updated_count = 0

            # 3. For each link, fetch detail page
            for i, link in enumerate(hymn_links):
                # Throttle to avoid hammering
                time.sleep(1)
                self.stdout.write(f"Scraping [{i+1}/{len(hymn_links)}] {link}")

                resp = requests.get(link, headers=headers)
                if resp.status_code != 200:
                    self.stdout.write(self.style.ERROR(f"Failed to fetch {link}"))
                    continue

                detail_soup = BeautifulSoup(resp.text, "html.parser")

                h2s = detail_soup.find_all("h2")
                raw_title = h2s[-1].text.strip() if h2s else "Unknown Title"

                # Parse number and service_music from URL or title
                # e.g. https://hymnary.org/hymn/EH1982/S4 or 123
                match = re.search(r"/([^/]+)$", link)
                raw_num = match.group(1) if match else ""
                service_music = False
                if raw_num.upper().startswith("S"):
                    service_music = True
                    raw_num = raw_num[1:]

                try:
                    num = int(re.sub(r"\D", "", raw_num))
                except ValueError:
                    self.stdout.write(
                        self.style.WARNING(
                            f"Skipping {link} - invalid number {raw_num}"
                        )
                    )
                    continue

                # 4. Extract text/tune info
                text_info = {}
                tune_info = {}
                text_copyrighted = False
                music_copyrighted = False
                tune_name = None

                # Locate the Text Information table
                text_div = detail_soup.find("div", id="text")
                if text_div:
                    for tr in text_div.find_all("tr"):
                        ths = tr.find_all("th")
                        tds = tr.find_all("td")
                        if ths and tds:
                            key = ths[0].text.strip().replace(":", "")
                            val = tds[0].text.strip()
                            text_info[key] = val
                            if (
                                key.lower() == "copyright"
                                and "public domain" not in val.lower()
                            ):
                                text_copyrighted = True

                # Locate the Tune Information table
                tune_div = detail_soup.find("div", id="tune")
                if tune_div:
                    for tr in tune_div.find_all("tr"):
                        ths = tr.find_all("th")
                        tds = tr.find_all("td")
                        if ths and tds:
                            key = ths[0].text.strip().replace(":", "")
                            val = tds[0].text.strip()
                            tune_info[key] = val
                            if key.lower() == "tune name":
                                tune_name = val
                            if (
                                key.lower() == "copyright"
                                and "public domain" not in val.lower()
                            ):
                                music_copyrighted = True

                with transaction.atomic():
                    tune_obj = None
                    if tune_name:
                        tune_obj, _ = Tune.objects.get_or_create(tune_name=tune_name)

                    if self.dry_run:
                        self.stdout.write(f"Dry run: Would save {raw_title} ({num})")
                        continue

                    hymn, created = Hymn.objects.update_or_create(
                        hymnal=hymnal,
                        service_music=service_music,
                        number=num,
                        defaults={
                            "name": raw_title,
                            "tune": tune_obj,
                            "source_url": link,
                            "text_information": text_info,
                            "tune_information": tune_info,
                            "text_copyrighted": text_copyrighted,
                            "music_copyrighted": music_copyrighted,
                        },
                    )

                    if created:
                        created_count += 1
                    else:
                        updated_count += 1

                    # Look for lyrics
                    self._parse_lyrics(detail_soup, hymn)

                    # Look for page scan
                    self._download_page_scan(detail_soup, hymn, headers)

            self.stdout.write(
                self.style.SUCCESS(
                    f"Finished {code}: {created_count} created, {updated_count} updated."
                )
            )

    def _parse_lyrics(self, soup, hymn):
        text_div = soup.find("div", id="text")
        if not text_div:
            return

        p_tags = text_div.find_all("p", recursive=False)
        if not p_tags:
            # Fallback if wrapped
            p_tags = text_div.find_all("p")

        if not p_tags:
            return

        # Clear old lyrics for idempotency
        hymn.verses.all().delete()

        verse_num = 1
        for p in p_tags:
            lines = p.decode_contents().split("<br/>")
            if not lines or len(lines) == 0:
                continue

            # Clean HTML from lines
            clean_lines = [BeautifulSoup(l, "html.parser").text.strip() for l in lines]
            clean_lines = [l for l in clean_lines if l]

            if clean_lines:
                verse = Verse.objects.create(hymn=hymn, number=verse_num)
                for order, txt in enumerate(clean_lines):
                    VerseLine.objects.create(verse=verse, order=order + 1, text=txt)
                verse_num += 1

    def _download_page_scan(self, soup, hymn, headers):
        if hymn.score:
            return  # Don't overwrite if it already exists

        # Hymnary usually has an image scan in a div w/ class 'page-scan' or similar
        img_tag = soup.select_one("#page_scans img")
        if not img_tag or not img_tag.get("src"):
            return

        img_url = img_tag["src"]
        if not img_url.startswith("http"):
            img_url = f"https://hymnary.org{img_url}"

        # To get the high-res, often you can transform the thumbnail URL or follow a link.
        # For simplicity in this skeleton, we will download the `img_url`.
        try:
            resp = requests.get(img_url, headers=headers)
            if resp.status_code == 200:
                hymn.score.save(
                    f"{hymn.hymnal.name}_{hymn.number}.png",
                    File(BytesIO(resp.content)),
                    save=True,
                )
        except Exception as e:
            self.stdout.write(
                self.style.WARNING(f"Failed to fetch score for {hymn}: {e}")
            )
