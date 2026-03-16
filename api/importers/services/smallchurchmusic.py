import os
import re
import tempfile
import zipfile
from io import BytesIO
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup
from core.models import Hymn
from django.core.files.base import ContentFile
from django.db.models import Q
from django.utils import timezone
from importers.models import ImportIssue, ImportRun

HYMNALS_CONFIG = {
    "eh1982": {
        "url": "https://smallchurchmusic.weebly.com/-hymnal-us-1982.html",
        "name": "The Hymnal 1982",
    },
    "hpec1940": {
        "url": "https://smallchurchmusic.weebly.com/-hymnal-us-1940.html",
        "name": "The Hymnal 1940",
    },
}


def normalize(value):
    return re.sub(r"[^a-z0-9]+", "", (value or "").lower())


class SmallChurchMusicImporter:
    headers = {"User-Agent": "Mozilla/5.0 (compatible; HymnalRecorderBot/2.0)"}

    def __init__(self, stdout=None, dry_run=False, overwrite=False):
        self.stdout = stdout
        self.dry_run = dry_run
        self.overwrite = overwrite
        self.session = requests.Session()
        self.session.headers.update(self.headers)

    def run(self, code):
        config = HYMNALS_CONFIG[code]
        run = ImportRun.objects.create(
            source="smallchurchmusic",
            hymnal_code=code,
            dry_run=self.dry_run,
            overwrite=self.overwrite,
        )
        summary = {
            "attached": 0,
            "replaced": 0,
            "unchanged": 0,
            "ambiguous": 0,
            "skipped": 0,
            "failed": 0,
        }
        try:
            soup = self.fetch_soup(config["url"])
            organ_links = soup.find_all("a", string=re.compile(r"Organ", re.IGNORECASE))
            for anchor in organ_links:
                result = self.process_link(anchor, config, run)
                summary[result] += 1
            run.status = "Completed"
        except Exception as exc:  # pragma: no cover - defensive logging
            summary["failed"] += 1
            run.status = "Failed"
            self.record_issue(run, "Failed", str(exc))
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

    def fetch_soup(self, url):
        response = self.session.get(url, timeout=20)
        response.raise_for_status()
        return BeautifulSoup(response.text, "html.parser")

    def process_link(self, anchor, config, run):
        href = anchor.get("href")
        if not href:
            return "skipped"
        href = urljoin(config["url"], href)
        context = anchor.find_parent(["tr", "p", "li", "div"]) or anchor.parent
        context_text = context.get_text(" ", strip=True)
        number_hint, title_hint = self.parse_context(context_text, href)
        candidates = self.find_hymn_candidates(config["name"], number_hint, title_hint)
        if not candidates:
            self.record_issue(
                run,
                "Skipped",
                "No local hymn match found",
                source_url=href,
                payload={"context": context_text},
            )
            return "skipped"
        if len(candidates) > 1:
            ranked = self.rank_hymn_candidates(candidates, title_hint, context_text)
            if len(ranked) != 1:
                self.record_issue(
                    run,
                    "Ambiguous",
                    "Multiple hymn matches found",
                    source_url=href,
                    payload={
                        "context": context_text,
                        "candidates": [hymn.name for hymn in candidates],
                    },
                )
                return "ambiguous"
            hymn = ranked[0]
        else:
            hymn = candidates[0]

        if hymn.organ_music and not self.overwrite:
            return "unchanged"
        if self.dry_run:
            return "attached"

        response = self.session.get(href, timeout=30)
        response.raise_for_status()
        with tempfile.TemporaryDirectory() as directory:
            archive_path = os.path.join(directory, "organ.zip")
            with open(archive_path, "wb") as handle:
                handle.write(response.content)
            with zipfile.ZipFile(archive_path, "r") as archive:
                mp3_files = [
                    name for name in archive.namelist() if name.lower().endswith(".mp3")
                ]
                if not mp3_files:
                    self.record_issue(
                        run,
                        "Failed",
                        "No MP3 files found in archive",
                        source_url=href,
                        hymn=hymn,
                    )
                    return "failed"
                selected = self.select_mp3(mp3_files, hymn, title_hint, context_text)
                if not selected:
                    self.record_issue(
                        run,
                        "Ambiguous",
                        "Unable to select a single MP3 from archive",
                        source_url=href,
                        hymn=hymn,
                        payload={"files": mp3_files},
                    )
                    return "ambiguous"
                if hymn.organ_music and self.overwrite:
                    hymn.organ_music.delete(save=False)
                    result = "replaced"
                else:
                    result = "attached"
                hymn.organ_music.save(
                    f"{config['name']}_{hymn.display_number}_{os.path.basename(selected)}",
                    ContentFile(archive.read(selected)),
                    save=True,
                )
                return result

    def parse_context(self, text, href):
        match = re.search(
            r"([S]?\d+(?:/\d+)?)\s*[-–.]?\s*(.*?)(?:\s+Organ|$)", text, re.IGNORECASE
        )
        if match:
            return match.group(1), match.group(2).strip()
        file_match = re.search(r"(\d+(?:_\d+)?)\.zip", href, re.IGNORECASE)
        if file_match:
            return file_match.group(1).replace("_", "/"), ""
        return None, ""

    def find_hymn_candidates(self, hymnal_name, number_hint, title_hint):
        queryset = Hymn.objects.select_related("tune", "hymnal").filter(
            hymnal__name=hymnal_name
        )
        if number_hint:
            base_number = int(re.match(r"\d+", number_hint).group())
            queryset = queryset.filter(number=base_number)
        candidates = list(queryset)
        if len(candidates) <= 1:
            return candidates
        ranked = self.rank_hymn_candidates(candidates, title_hint, title_hint)
        return ranked or candidates

    def rank_hymn_candidates(self, candidates, title_hint, context_text):
        title_token = normalize(title_hint)
        context_token = normalize(context_text)
        scored = []
        for hymn in candidates:
            score = 0
            hymn_name = normalize(hymn.name)
            tune_name = normalize(hymn.tune.tune_name if hymn.tune else "")
            if title_token and title_token in hymn_name:
                score += 4
            if title_token and title_token in tune_name:
                score += 2
            if context_token and hymn_name and hymn_name in context_token:
                score += 2
            if context_token and tune_name and tune_name in context_token:
                score += 1
            scored.append((score, hymn))
        scored.sort(key=lambda pair: pair[0], reverse=True)
        if not scored or scored[0][0] == 0:
            return []
        top_score = scored[0][0]
        winners = [hymn for score, hymn in scored if score == top_score]
        return winners

    def select_mp3(self, mp3_files, hymn, title_hint, context_text):
        if len(mp3_files) == 1:
            return mp3_files[0]
        title_token = normalize(title_hint or hymn.name)
        tune_token = normalize(hymn.tune.tune_name if hymn.tune else "")
        context_token = normalize(context_text)
        scored = []
        for filename in mp3_files:
            token = normalize(filename)
            score = 0
            if title_token and title_token in token:
                score += 4
            if tune_token and tune_token in token:
                score += 2
            if context_token and token in context_token:
                score += 1
            scored.append((score, filename))
        scored.sort(key=lambda pair: pair[0], reverse=True)
        if not scored or scored[0][0] == 0:
            return None
        if len(scored) > 1 and scored[0][0] == scored[1][0]:
            return None
        return scored[0][1]
