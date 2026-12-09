from __future__ import annotations

import html
import re
from urllib.parse import parse_qs, urlparse

from .base import Source, SourceError, Stream, Subtitle, Video

LANG_NAMES = {
    "cze": ("cs", "Čeština"),
    "ces": ("cs", "Čeština"),
    "cz": ("cs", "Čeština"),
    "slo": ("sk", "Slovenčina"),
    "slk": ("sk", "Slovenčina"),
    "sk": ("sk", "Slovenčina"),
    "eng": ("en", "English"),
    "en": ("en", "English"),
}

VIDEO_RE = re.compile(r'videos\.push\(\{\s*src:\s*"([^"]+)"[^}]*?label:\s*\'([^\']*)\'', re.S)
TRACK_RE = re.compile(
    r'\{\s*src:\s*"([^"]+\.vtt[^"]*)",\s*srclang:\s*"([^"]*)",\s*label:\s*"([^"]*)"', re.S
)
JW_SOURCE_RE = re.compile(r'\{\s*file:\s*"([^"]+\.mp4[^"]*)",\s*label:\s*\'([^\']*)\'')
JW_TRACK_RE = re.compile(r'\{\s*file:\s*"([^"]+\.vtt[^"]*)",[^}]*?label:\s*"([^"]*)"')


class PrehrajTo(Source):
    id = "prehrajto"
    name = "Přehraj.to"
    example = "https://prehrajto.cz/iseleve-05-cztitulky/649f554d8bd7c"
    page_hosts = ("prehrajto.cz", "prehraj.to")
    media_hosts = ("premiumcdn.net",)

    def resolve(self, url: str) -> Video:
        if not self.accepts_page(url):
            raise SourceError("Odkaz nie je zo stránky Přehraj.to (prehrajto.cz).")

        page = self.fetch(url).decode("utf-8", errors="replace")

        streams = [Stream(url=src, label=label or "video") for src, label in VIDEO_RE.findall(page)]
        if not streams:
            streams = [Stream(url=src, label=label or "video") for src, label in JW_SOURCE_RE.findall(page)]
        streams = _unique(streams, lambda s: s.url)
        if not streams:
            raise SourceError("Na stránke som nenašiel video. Súbor mohol byť zmazaný alebo sa zmenila stránka.")

        subtitles = [_subtitle(src, label) for src, _lang, label in TRACK_RE.findall(page)]
        if not subtitles:
            subtitles = [_subtitle(src, label) for src, label in JW_TRACK_RE.findall(page)]
        subtitles = _unique(subtitles, lambda s: s.url)
        _mark_default(subtitles)

        return Video(
            title=_title(page),
            page_url=url,
            streams=streams,
            subtitles=subtitles,
            duration=_meta(page, "duration"),
            thumbnail=_meta(page, "thumbnailUrl"),
            expires=_expires(streams[0].url),
        )


def _subtitle(src: str, label: str) -> Subtitle:
    code = label.rsplit("-", 1)[-1].strip().lower()
    lang, name = LANG_NAMES.get(code, ("", label))
    return Subtitle(url=src, label=name, lang=lang)


def _mark_default(subtitles: list[Subtitle]) -> None:
    for preferred in ("cs", "sk"):
        for sub in subtitles:
            if sub.lang == preferred:
                sub.default = True
                return
    if subtitles:
        subtitles[0].default = True


def _title(page: str) -> str:
    match = re.search(r'<meta itemprop="name" content="([^"]+)"', page) or re.search(
        r"<title>([^<]+?)(?: - online ke zhlédnutí.*)?</title>", page
    )
    return html.unescape(match.group(1)).strip() if match else "Video"


def _meta(page: str, prop: str) -> str | None:
    match = re.search(rf'<meta itemprop="{prop}" content="([^"]+)"', page)
    return html.unescape(match.group(1)) if match else None


def _expires(url: str) -> int | None:
    value = parse_qs(urlparse(url).query).get("expires", [None])[0]
    return int(value) if value and value.isdigit() else None


def _unique(items, key):
    seen = set()
    result = []
    for item in items:
        k = key(item)
        if k not in seen:
            seen.add(k)
            result.append(item)
    return result
