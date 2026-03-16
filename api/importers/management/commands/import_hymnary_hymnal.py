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
    "eh1982": {
        "url": "https://hymnary.org/hymnal/EH1982",
        "name": "The Hymnal 1982",
        "order": 0,
    },
    "hpec1940": {
        "url": "https://hymnary.org/hymnal/HPEC1940",
        "name": "The Hymnal 1940",
        "order": 1,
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
        parser.add_argument(
            "--skip-service-music",
            action="store_true",
            help="Skip hymns that start with 'S'",
        )

    def handle(self, *args, **options):
        target = options["hymnal"]
        self.dry_run = options["dry_run"]
        self.overwrite = options["overwrite"]
        self.skip_service_music = options["skip_service_music"]

        targets = ["eh1982", "hpec1940"] if target == "all" else [target]

        for code in targets:
            self.stdout.write(self.style.NOTICE(f"Importing {code}..."))
            hymnal_data = HYMNALS_CONFIG[code]
            if not self.dry_run:
                hymnal, _ = Hymnal.objects.get_or_create(
                    name=hymnal_data["name"],
                    defaults={
                        "hymnary_url": hymnal_data["url"],
                        "order": hymnal_data.get("order", 0),
                    },
                )

            hymn_links = []
            base_url = hymnal_data["url"]
            headers = {"User-Agent": "Mozilla/5.0 (compatible; HymnalRecorderBot/1.0)"}

            # Fetch first page to get total page count from pager-last
            self.stdout.write(f"Fetching index page: {base_url}")
            response = requests.get(base_url, headers=headers)
            if response.status_code != 200:
                self.stdout.write(self.style.ERROR(f"Failed to fetch {base_url}"))
                continue

            soup = BeautifulSoup(response.text, "html.parser")
            last_page = 0
            pager_last = soup.select_one(".pager-last a")
            if pager_last and pager_last.get("href"):
                match = re.search(r"[?&]page=(\d+)", pager_last["href"])
                if match:
                    last_page = int(match.group(1))

            # Iterate through all pages explicitly (more reliable than following pager-next)
            for page_num in range(last_page + 1):
                if page_num > 0:
                    time.sleep(0.5)  # Throttle index page fetches
                    page_url = f"{base_url}?page={page_num}"
                    self.stdout.write(f"Fetching index page: {page_url}")
                    response = requests.get(page_url, headers=headers)
                    if response.status_code != 200:
                        self.stdout.write(
                            self.style.ERROR(f"Failed to fetch {page_url}")
                        )
                        continue
                    soup = BeautifulSoup(response.text, "html.parser")

                for a in soup.find_all("a", href=True):
                    href = a["href"].split("#")[0]  # Strip fragments
                    if f"/hymn/{code.upper()}" in href and "/page/" not in href:
                        if self.skip_service_music:
                            # Exclude service music (S-prefixed numbers) when building list
                            match = re.search(r"/([^/]+)$", href.split("?")[0])
                            if (
                                match
                                and match.group(1).upper().startswith("S")
                                and match.group(1)[1:].isdigit()
                            ):
                                continue
                        if not href.startswith("http"):
                            href = f"https://hymnary.org{href}"
                        hymn_links.append(href)

            # Deduplicate while preserving order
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
                # Strip leading number and optional dot from title (e.g. "1. Father" -> "Father", "S1. O Lord" -> "O Lord")
                raw_title = re.sub(r"^(?:S)?\d+\.?\s*", "", raw_title)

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

                # Hymnary uses tables with span.hy_infoLabel / span.hy_infoItem (not th/td)
                for tbl in detail_soup.find_all("table", class_="infoTable"):
                    first_row = tbl.find("tr")
                    if not first_row:
                        continue

                    row_text = first_row.text.lower()

                    if "text information" in row_text:
                        for tr in tbl.find_all("tr", class_="result-row"):
                            label_span = tr.find("span", class_="hy_infoLabel")
                            item_span = tr.find("span", class_="hy_infoItem")
                            if label_span and item_span:
                                key = label_span.text.strip().rstrip(":")
                                val = item_span.get_text(strip=True)
                                text_info[key] = val
                                if (
                                    key.lower() == "copyright"
                                    and "public domain" not in val.lower()
                                ):
                                    text_copyrighted = True

                    if "tune information" in row_text:
                        for tr in tbl.find_all("tr", class_="result-row"):
                            label_span = tr.find("span", class_="hy_infoLabel")
                            item_span = tr.find("span", class_="hy_infoItem")
                            if label_span and item_span:
                                key = label_span.text.strip().rstrip(":")
                                val = item_span.get_text(strip=True)
                                tune_info[key] = val
                                if key.lower() == "name":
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
                    # Remove leading numbers like "1 " or "1. "
                    clean_txt = re.sub(r"^\d+\.?\s*", "", txt)
                    VerseLine.objects.create(
                        verse=verse, order=order + 1, text=clean_txt
                    )
                verse_num += 1

    def _download_page_scan(self, soup, hymn, headers):
        if hymn.score:
            return  # Don't overwrite if it already exists

        # Score tab content is in div#score; image has class instance_pagescan
        score_div = soup.find("div", id="score")
        img_tag = None
        if score_div:
            img_tag = score_div.find("img", class_="instance_pagescan")
        if not img_tag:
            img_tag = soup.find("img", class_="instance_pagescan")
        if not img_tag:
            for img in soup.find_all("img"):
                src = img.get("src", "")
                if "/page/fetch/" in src:
                    img_tag = img
                    break

        if not img_tag or not img_tag.get("src"):
            return

        img_url = img_tag["src"]
        if not img_url.startswith("http"):
            img_url = f"https://hymnary.org{img_url}"

        # Use high-res URL: /page/fetch/EH1982/229/low/1 -> /page/fetch/EH1982/229/high
        img_url = re.sub(r"/low(?:/\d+)?$", "/high", img_url)

        try:
            resp = requests.get(img_url, headers=headers)
            if resp.status_code == 200:
                # Determine extension from Content-Type or default to png
                content_type = resp.headers.get("Content-Type", "")
                ext = "png" if "png" in content_type else "jpg"
                hymn.score.save(
                    f"{hymn.hymnal.name}_{hymn.number}.{ext}",
                    File(BytesIO(resp.content)),
                    save=True,
                )
        except Exception as e:
            self.stdout.write(
                self.style.WARNING(f"Failed to fetch score for {hymn}: {e}")
            )
