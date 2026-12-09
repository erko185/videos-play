from __future__ import annotations

import ast
import base64
import codecs
import html
import json
import re
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import parse_qs, quote, urljoin, urlparse

from .base import Source, SourceError, Stream, Subtitle, Video

PLAYER_RE = re.compile(r'<li link="([^"]*/prehravace_final/player\.php\?[^"]*)"')
INNER_RE = re.compile(r'src="(//serialy\.bombuj\.[a-z]+/serial/prehravace_final/[^"]+)"')
EMBED_RE = re.compile(r'<iframe[^>]+src="([^"]+)"')
VOE_REDIRECT_RE = re.compile(r"window\.location\.href\s*=\s*'(https?://[^']+/e/[^']+)'")
VOE_JSON_RE = re.compile(r'<script type="application/json">(.*?)</script>', re.S)
VOE_JUNK = ("@$", "^^", "~@", "%?", "*~", "!!", "#&")
STREAMTAPE_RE = re.compile(
    r"getElementById\('robotlink'\)\.innerHTML\s*=\s*'([^']*)'\s*\+\s*\('([^']*)'\)((?:\.substring\(\d+\))*)"
)
EPISODE_RE = re.compile(r"-(\d+)x(\d+)/?$")
HOST_ORDER = ("streamtape.com", "voe2.sx", "voe.sx")


class Bombuj(Source):
    id = "bombuj"
    name = "Bombuj"
    example = "https://serialy.bombuj.si/serial/dexter-vzkriseni-2025-2x6"
    page_hosts = ("bombuj.si", "bombuj.sk", "bombuj.tv")

    def __init__(self) -> None:
        self._subtitle_hosts: set[str] = set()

    def accepts_media(self, url: str) -> bool:
        return urlparse(url).scheme == "https" and (urlparse(url).hostname or "") in self._subtitle_hosts

    def resolve(self, url: str) -> Video:
        if not self.accepts_page(url):
            raise SourceError("Odkaz nie je zo stránky Bombuj (bombuj.si).")

        page = self.fetch(url).decode("utf-8", errors="replace")
        players = _players(page, url)
        if not players:
            raise SourceError("Na stránke som nenašiel žiadny prehrávač.")

        with ThreadPoolExecutor(max_workers=len(players)) as pool:
            results = list(pool.map(lambda p: self._resolve_player(*p), players))

        streams = [s for found, _subs, _exp in results for s in found]
        if not streams:
            raise SourceError("Video sa nepodarilo nájsť na žiadnom podporovanom hostingu (Streamtape, VOE).")
        subtitles = [s for _streams, found, _exp in results for s in found]
        self._subtitle_hosts.update(urlparse(s.url).hostname or "" for s in subtitles)
        if subtitles:
            subtitles[0].default = True

        return Video(
            title=_title(page, url),
            page_url=url,
            streams=streams,
            subtitles=subtitles,
            thumbnail=_thumbnail(page, url),
            expires=min((e for _s, _t, e in results if e), default=None),
        )

    def _resolve_player(self, host: str, player_url: str) -> tuple[list[Stream], list[Subtitle], int | None]:
        try:
            embed = self._embed_url(player_url)
            if not embed:
                return [], [], None
            if "streamtape" in host:
                return self._streamtape(embed)
            if host.startswith("voe"):
                return self._voe(embed)
        except SourceError:
            pass
        return [], [], None

    def _embed_url(self, player_url: str) -> str | None:
        player = self.fetch(player_url, referer=player_url).decode("utf-8", errors="replace")
        inner = INNER_RE.search(player)
        if not inner:
            return None
        wrapper_url = quote("https:" + html.unescape(inner.group(1)), safe=":/?&=%")
        wrapper = self.fetch(wrapper_url, referer=player_url).decode("utf-8", errors="replace")
        embed = EMBED_RE.search(wrapper)
        return urljoin("https:", html.unescape(embed.group(1))) if embed else None

    def _streamtape(self, embed: str) -> tuple[list[Stream], list[Subtitle], int | None]:
        page = self.fetch(embed, referer="https://serialy.bombuj.si/").decode("utf-8", errors="replace")
        matches = STREAMTAPE_RE.findall(page)
        if not matches:
            return [], [], None
        prefix, token, substrings = matches[-1]
        for n in re.findall(r"\d+", substrings):
            token = token[int(n):]
        video_url = urljoin("https:", prefix + token) + "&stream=1"
        subtitles = []
        subtitle_file = parse_qs(urlparse(embed).query).get("c1_file", [""])[0]
        if subtitle_file.startswith("https://"):
            subtitles.append(Subtitle(url=subtitle_file, label="Slovenčina / Čeština", lang="sk"))
        return [Stream(url=video_url, label="Streamtape")], subtitles, _int(parse_qs(urlparse(video_url).query), "expires")

    def _voe(self, embed: str) -> tuple[list[Stream], list[Subtitle], int | None]:
        page = self.fetch(embed, referer="https://serialy.bombuj.si/").decode("utf-8", errors="replace")
        redirect = VOE_REDIRECT_RE.search(page)
        if redirect and not VOE_JSON_RE.search(page):
            embed = redirect.group(1)
            page = self.fetch(embed, referer=embed).decode("utf-8", errors="replace")
        data = _voe_decode(page)
        if not data:
            return [], [], None

        streams = []
        fallback = data.get("fallback") or []
        if isinstance(fallback, str):
            fallback = ast.literal_eval(fallback)
        for item in fallback:
            if isinstance(item, dict) and item.get("file") and item.get("type", "mp4") == "mp4":
                label = f"VOE {item['label']}p" if item.get("label") else "VOE"
                streams.append(Stream(url=item["file"], label=label))
        if not streams and data.get("source"):
            streams.append(Stream(url=data["source"], label="VOE (HLS)", type="application/x-mpegURL"))

        subtitles = []
        for caption in data.get("captions") or []:
            if isinstance(caption, dict) and caption.get("file"):
                subtitles.append(Subtitle(
                    url=urljoin(embed, caption["file"]),
                    label=caption.get("label") or "Titulky",
                    lang=caption.get("language") or "",
                ))

        expires = None
        if streams:
            query = parse_qs(urlparse(streams[0].url).query)
            start, ttl = _int(query, "s"), _int(query, "e")
            expires = start + ttl if start and ttl else None
        return streams, subtitles, expires


def _players(page: str, page_url: str) -> list[tuple[str, str]]:
    players = {}
    for link in PLAYER_RE.findall(page):
        link = quote(urljoin(page_url, html.unescape(link)), safe=":/?&=%")
        host = parse_qs(urlparse(link).query).get("vh", [""])[0]
        if host in HOST_ORDER and host not in players:
            players[host] = link
    return sorted(players.items(), key=lambda p: HOST_ORDER.index(p[0]))


def _voe_decode(page: str) -> dict | None:
    match = VOE_JSON_RE.search(page)
    if not match:
        return None
    try:
        value = json.loads(match.group(1))
        value = codecs.encode(value[0] if isinstance(value, list) else value, "rot13")
        for junk in VOE_JUNK:
            value = value.replace(junk, "")
        value = "".join(chr(ord(c) - 3) for c in base64.b64decode(value).decode())[::-1]
        return json.loads(base64.b64decode(value))
    except (ValueError, TypeError, IndexError):
        return None


def _title(page: str, url: str) -> str:
    match = re.search(r"<h1[^>]*>(?:<a[^>]*>)?([^<]+)", page) or re.search(r"<title>([^<|]+)", page)
    title = html.unescape(match.group(1)).strip() if match else "Video"
    episode = EPISODE_RE.search(urlparse(url).path)
    return f"{title} – S{int(episode.group(1)):02d}E{int(episode.group(2)):02d}" if episode else title


def _thumbnail(page: str, url: str) -> str | None:
    match = re.search(r'og:image" content="([^"]+)"', page)
    return urljoin(url, match.group(1)) if match else None


def _int(query: dict, key: str) -> int | None:
    value = query.get(key, [None])[0]
    return int(value) if value and value.isdigit() else None
