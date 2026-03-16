import re
import time
from io import BytesIO
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup
from core.models import Hymn, Hymnal, Tune, Verse, VerseLine
from django.core.files.base import ContentFile
from django.db import transaction
from django.utils import timezone
from importers.models import ImportIssue, ImportRun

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


class HymnaryImporter:
    headers = {"User-Agent": "Mozilla/5.0 (compatible; HymnalRecorderBot/2.0)"}

    def __init__(
        self, stdout=None, dry_run=False, overwrite=False, skip_service_music=False
    ):
        self.stdout = stdout
        self.dry_run = dry_run
        self.overwrite = overwrite
        self.skip_service_music = skip_service_music
        self.session = requests.Session()
        self.session.headers.update(self.headers)

    def run(self, code):
        config = HYMNALS_CONFIG[code]
        run = ImportRun.objects.create(
            source="hymnary",
            hymnal_code=code,
            dry_run=self.dry_run,
            overwrite=self.overwrite,
        )
        summary = {
            "created": 0,
            "updated": 0,
            "unchanged": 0,
            "failed": 0,
            "lyrics_imported": 0,
            "page_scans_imported": 0,
            "discovered": 0,
        }
        try:
            hymnal, _ = Hymnal.objects.get_or_create(
                name=config["name"],
                defaults={"hymnary_url": config["url"], "order": config["order"]},
            )
            links = self.discover_hymn_links(config["url"], code)
            summary["discovered"] = len(links)
            self.log(f"Discovered {len(links)} hymn pages for {code}")
            for index, link in enumerate(links, start=1):
                try:
                    time.sleep(0.2)
                    hymn_summary = self.import_hymn(hymnal, link)
                    summary[hymn_summary["status"]] += 1
                    summary["lyrics_imported"] += hymn_summary["lyrics_imported"]
                    summary["page_scans_imported"] += hymn_summary["page_scan_imported"]
                    self.log(
                        f"[{index}/{len(links)}] {link} -> {hymn_summary['status']}"
                    )
                except Exception as exc:  # pragma: no cover - defensive logging
                    summary["failed"] += 1
                    self.record_issue(run, "Failed", str(exc), source_url=link)
            run.status = "Completed"
        except Exception as exc:  # pragma: no cover - defensive logging
            summary["failed"] += 1
            run.status = "Failed"
            self.record_issue(run, "Failed", str(exc), payload={"stage": "run"})
        run.summary = summary
        run.completed_at = timezone.now()
        run.save(update_fields=["status", "summary", "completed_at", "modified_at"])
        return summary

    def log(self, message):
        if self.stdout:
            self.stdout.write(message)

    def record_issue(
        self, run, issue_type, message, source_url=None, hymn=None, payload=None
    ):
        ImportIssue.objects.create(
            run=run,
            issue_type=issue_type,
            message=message,
            source_url=source_url,
            hymn=hymn,
            payload=payload or {},
        )

    def discover_hymn_links(self, base_url, code):
        page_queue = [base_url]
        seen_pages = set()
        hymn_links = []
        while page_queue:
            page_url = page_queue.pop(0)
            if page_url in seen_pages:
                continue
            seen_pages.add(page_url)
            soup = self.fetch_soup(page_url)
            for anchor in soup.select("a[href]"):
                href = urljoin("https://hymnary.org", anchor["href"].split("#")[0])
                if (
                    f"/hymnal/{code.upper()}" in href
                    and href not in seen_pages
                    and href not in page_queue
                ):
                    if "/hymn/" not in href and "/page/" not in href:
                        page_queue.append(href)
                if f"/hymn/{code.upper()}" in href and "/page/" not in href:
                    hymn_links.append(href)
        links = list(dict.fromkeys(hymn_links))
        if self.skip_service_music:
            links = [link for link in links if not re.search(r"/S\d+$", link)]
        return links

    def fetch_soup(self, url):
        response = self.session.get(url, timeout=20)
        response.raise_for_status()
        return BeautifulSoup(response.text, "html.parser")

    def import_hymn(self, hymnal, link):
        soup = self.fetch_soup(link)
        identifier = link.rstrip("/").split("/")[-1]
        service_music = identifier.upper().startswith("S")
        if self.skip_service_music and service_music:
            return {
                "status": "unchanged",
                "lyrics_imported": 0,
                "page_scan_imported": 0,
            }
        raw_number = identifier[1:] if service_music else identifier
        number = int(re.sub(r"[^\d].*$", "", raw_number))
        title, tune_name = self.extract_title_and_tune(soup)
        text_info, tune_info, text_copyrighted, music_copyrighted = (
            self.extract_metadata(soup)
        )
        raw_lyrics, structured_verses = self.extract_lyrics(soup)
        page_scan = self.extract_page_scan_url(soup)

        hymn = Hymn.objects.filter(
            hymnal=hymnal, service_music=service_music, number=number
        ).first()
        if not hymn and link:
            hymn = Hymn.objects.filter(source_url=link).first()

        created = hymn is None
        if created:
            hymn = Hymn(hymnal=hymnal, service_music=service_music, number=number)

        tune_obj = None
        if tune_name:
            tune_obj, _ = Tune.objects.get_or_create(tune_name=tune_name)

        changed = self.apply_hymn_fields(
            hymn,
            {
                "name": title,
                "tune": tune_obj,
                "source_url": link,
                "raw_lyrics": raw_lyrics,
                "text_information": text_info,
                "tune_information": tune_info,
                "text_copyrighted": text_copyrighted,
                "music_copyrighted": music_copyrighted,
            },
            created=created,
        )

        lyrics_imported = 0
        page_scan_imported = 0
        if not self.dry_run and (created or changed):
            hymn.save()
        if not self.dry_run:
            lyrics_imported = self.save_lyrics(hymn, raw_lyrics, structured_verses)
            page_scan_imported = self.save_page_scan(hymn, page_scan)

        if created:
            status = "created"
        elif changed or lyrics_imported or page_scan_imported:
            status = "updated"
        else:
            status = "unchanged"
        return {
            "status": status,
            "lyrics_imported": 1 if lyrics_imported else 0,
            "page_scan_imported": 1 if page_scan_imported else 0,
        }

    def apply_hymn_fields(self, hymn, imported, created=False):
        changed = False
        for field, value in imported.items():
            current = getattr(hymn, field)
            should_update = self.overwrite or created
            if not should_update:
                if field in {"text_copyrighted", "music_copyrighted"}:
                    should_update = bool(value) and current is False
                elif field in {"text_information", "tune_information"}:
                    should_update = not current
                else:
                    should_update = current in (None, "", {})
            if should_update and current != value:
                setattr(hymn, field, value)
                changed = True
        return changed

    def extract_title_and_tune(self, soup):
        title = None
        tune_name = None
        for row in soup.select(".infoBubble tr"):
            cells = row.find_all("td")
            if len(cells) < 2:
                continue
            label = cells[0].get_text(" ", strip=True).rstrip(":").lower()
            value = cells[1].get_text(" ", strip=True)
            if label in {"text", "title", "name"} and not title:
                title = value
            if label == "tune" and not tune_name:
                tune_name = value
        if not title:
            h2 = soup.select_one("h2.page-title")
            title = h2.get_text(" ", strip=True) if h2 else "Untitled hymn"
            title = re.sub(r"^.*?#\s*", "", title)
        return title.strip(), (tune_name.strip() if tune_name else None)

    def extract_metadata(self, soup):
        text_info = {}
        tune_info = {}
        text_copyrighted = False
        music_copyrighted = False
        for table in soup.find_all("table", class_="infoTable"):
            heading = table.get_text(" ", strip=True).lower()
            target = None
            if "text information" in heading:
                target = text_info
            elif "tune information" in heading:
                target = tune_info
            if target is None:
                continue
            for row in table.find_all("tr", class_="result-row"):
                label = row.find("span", class_="hy_infoLabel")
                value = row.find("span", class_="hy_infoItem")
                if not label or not value:
                    continue
                key = label.get_text(" ", strip=True).rstrip(":")
                val = value.get_text(" ", strip=True)
                target[key] = val
                if key.lower() == "copyright" and "public domain" not in val.lower():
                    if target is text_info:
                        text_copyrighted = True
                    else:
                        music_copyrighted = True
        return text_info, tune_info, text_copyrighted, music_copyrighted

    def extract_lyrics(self, soup):
        text_div = soup.find("div", id="text")
        if not text_div:
            return "", []
        verses = []
        raw_sections = []
        paragraphs = text_div.find_all("p", recursive=False) or text_div.find_all("p")
        verse_number = 1
        for paragraph in paragraphs:
            lines = []
            for chunk in (
                paragraph.decode_contents().replace("<br />", "<br/>").split("<br/>")
            ):
                clean = BeautifulSoup(chunk, "html.parser").get_text(" ", strip=True)
                clean = re.sub(r"^\d+\.?\s*", "", clean)
                if clean:
                    lines.append(clean)
            if lines:
                verses.append((verse_number, lines))
                raw_sections.append("\n".join(lines))
                verse_number += 1
        return "\n\n".join(raw_sections), verses

    def save_lyrics(self, hymn, raw_lyrics, verses):
        changed = False
        if self.overwrite or not hymn.raw_lyrics:
            if hymn.raw_lyrics != raw_lyrics:
                hymn.raw_lyrics = raw_lyrics
                hymn.save(update_fields=["raw_lyrics", "modified_at"])
                changed = True
        if not verses:
            return changed
        if self.overwrite:
            hymn.verses.all().delete()
        elif hymn.verses.exists():
            return changed
        with transaction.atomic():
            hymn.verses.all().delete()
            for number, lines in verses:
                verse = Verse.objects.create(hymn=hymn, number=number)
                for order, line in enumerate(lines, start=1):
                    VerseLine.objects.create(verse=verse, order=order, text=line)
        return True

    def extract_page_scan_url(self, soup):
        score_section = soup.find("div", id="score") or soup
        for anchor in score_section.find_all("a", href=True):
            href = urljoin("https://hymnary.org", anchor["href"])
            if href.lower().endswith(".pdf"):
                return href
            if "/page/fetch/" in href:
                return re.sub(r"/low(?:/\d+)?$", "/high", href)
        image = score_section.find("img", class_="instance_pagescan")
        if image and image.get("src"):
            href = urljoin("https://hymnary.org", image["src"])
            return re.sub(r"/low(?:/\d+)?$", "/high", href)
        return None

    def save_page_scan(self, hymn, page_scan_url):
        if not page_scan_url:
            return False
        if hymn.score and not self.overwrite:
            return False
        response = self.session.get(page_scan_url, timeout=20)
        response.raise_for_status()
        content_type = response.headers.get("Content-Type", "").lower()
        extension = (
            "pdf"
            if "pdf" in content_type or page_scan_url.lower().endswith(".pdf")
            else "png"
        )
        if hymn.score and self.overwrite:
            hymn.score.delete(save=False)
        hymn.score.save(
            f"{hymn.hymnal.name}_{hymn.display_number}.{extension}",
            ContentFile(response.content),
            save=True,
        )
        return True
