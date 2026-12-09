from .base import Source, SourceError, Video
from .bombuj import Bombuj
from .prehrajto import PrehrajTo

SOURCES: dict[str, Source] = {s.id: s for s in (PrehrajTo(), Bombuj())}


def get_source(source_id: str) -> Source:
    try:
        return SOURCES[source_id]
    except KeyError:
        raise SourceError(f"Neznámy zdroj: {source_id}") from None


__all__ = ["SOURCES", "Source", "SourceError", "Video", "get_source"]
