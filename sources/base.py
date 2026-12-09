from __future__ import annotations

import os
import ssl
import urllib.request
from dataclasses import asdict, dataclass, field
from urllib.parse import urlparse

USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0 Safari/537.36"
)
SYSTEM_CA_FILES = ("/etc/ssl/cert.pem", "/opt/homebrew/etc/openssl@3/cert.pem", "/usr/local/etc/openssl@3/cert.pem")


def _ssl_context() -> ssl.SSLContext:
    context = ssl.create_default_context()
    if context.cert_store_stats()["x509_ca"]:
        return context
    for path in SYSTEM_CA_FILES:
        if os.path.isfile(path):
            context.load_verify_locations(cafile=path)
            break
    return context


SSL_CONTEXT = _ssl_context()


class SourceError(Exception):
    pass


@dataclass
class Stream:
    url: str
    label: str
    type: str = "video/mp4"


@dataclass
class Subtitle:
    url: str
    label: str
    lang: str
    default: bool = False


@dataclass
class Video:
    title: str
    page_url: str
    streams: list[Stream]
    subtitles: list[Subtitle] = field(default_factory=list)
    duration: str | None = None
    thumbnail: str | None = None
    expires: int | None = None

    def to_dict(self) -> dict:
        return asdict(self)


class Source:
    id: str = ""
    name: str = ""
    example: str = ""
    page_hosts: tuple[str, ...] = ()
    media_hosts: tuple[str, ...] = ()

    def resolve(self, url: str) -> Video:
        raise NotImplementedError

    def accepts_page(self, url: str) -> bool:
        return _host_matches(url, self.page_hosts)

    def accepts_media(self, url: str) -> bool:
        return _host_matches(url, self.media_hosts)

    def fetch(self, url: str, referer: str | None = None, timeout: int = 20) -> bytes:
        headers = {"User-Agent": USER_AGENT}
        if referer:
            headers["Referer"] = referer
        request = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(request, timeout=timeout, context=SSL_CONTEXT) as response:
                return response.read()
        except Exception as e:
            raise SourceError(f"Nepodarilo sa stiahnuť {urlparse(url).netloc}: {e}") from e

    def info(self) -> dict:
        return {"id": self.id, "name": self.name, "example": self.example}


def _host_matches(url: str, hosts: tuple[str, ...]) -> bool:
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        return False
    host = (parsed.hostname or "").lower()
    return any(host == h or host.endswith("." + h) for h in hosts)
