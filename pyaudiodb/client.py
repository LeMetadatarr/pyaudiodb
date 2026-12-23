from typing import List, Optional

from .version import __version__
from .transport import HostRateLimiter, hide_key_in_error, make_session

# Canonical user-agent string for this client. Keeping this in one place
# means a version bump doesn't need to touch the client constructor.
_USER_AGENT = f"pyaudiodb/{__version__}"

from .models import (
    AudioDBArtist,
    AudioDBAlbum,
    AudioDBDiscographyEntry,
    AudioDBTrack,
)


class AudioDBClient:
    """Client for the TheAudioDB v1 API.

    The default ``api_key`` is ``123``, the free key that
    theaudiodb.com/free_music_api documents, and requests are spaced for its
    limit of 30 per minute. With a paid key, pass ``requests_per_minute`` too.

    A method returns an empty list or ``None`` only when the API has no match.
    A failure raises: ``requests.RequestException`` for a network error, an
    HTTP error status (404 for a rejected key, 429 over the limit) or a body
    that is not JSON, and ``ValueError`` for JSON without the expected field.
    """

    BASE = "https://www.theaudiodb.com/api/v1/json"

    def __init__(self, user_agent: str = _USER_AGENT, *, api_key: str = "123",
                 requests_per_minute: Optional[int] = None):
        limiter = None
        if requests_per_minute is not None:
            limiter = HostRateLimiter(default_interval=60 / requests_per_minute)
        self._base = f"{self.BASE}/{api_key}"
        self._session = make_session(limiter=limiter)
        self._session.headers["User-Agent"] = user_agent
        self._session.headers["Accept"] = "application/json"

    def _get(self, path: str, **params) -> dict:
        try:
            r = self._session.get(f"{self._base}/{path}", params=params, timeout=10)
            r.raise_for_status()
            return r.json()
        except Exception as exc:  # its text quotes the address, which holds the key
            hide_key_in_error(exc)
            raise

    def _items(self, path: str, key: str, **params) -> list:
        """The records under *key*; the API sends ``null`` for no match."""
        data = self._get(path, **params)
        if not isinstance(data, dict) or key not in data:
            raise ValueError(f"{path}: the answer has no {key!r} field: {data!r:.200}")
        return data[key] or []

    # ------------------------------------------------------------------
    # Artist
    # ------------------------------------------------------------------

    def search_artist(self, name: str) -> List[AudioDBArtist]:
        items = self._items("search.php", "artists", s=name)
        return [AudioDBArtist.model_validate(a) for a in items]

    def get_artist(self, audiodb_id: str) -> Optional[AudioDBArtist]:
        artists = self._items("artist.php", "artists", i=audiodb_id)
        return AudioDBArtist.model_validate(artists[0]) if artists else None

    def get_artist_by_mbid(self, mbid: str) -> Optional[AudioDBArtist]:
        artists = self._items("artist-mb.php", "artists", i=mbid)
        return AudioDBArtist.model_validate(artists[0]) if artists else None

    # ------------------------------------------------------------------
    # Album
    # ------------------------------------------------------------------

    def search_album(self, artist: str, album: Optional[str] = None) -> List[AudioDBAlbum]:
        params = {"s": artist}
        if album:
            params["a"] = album
        items = self._items("searchalbum.php", "album", **params)
        return [AudioDBAlbum.model_validate(a) for a in items]

    def get_album(self, audiodb_id: str) -> Optional[AudioDBAlbum]:
        albums = self._items("album.php", "album", i=audiodb_id)
        return AudioDBAlbum.model_validate(albums[0]) if albums else None

    def get_album_by_mbid(self, mbid: str) -> Optional[AudioDBAlbum]:
        albums = self._items("album-mb.php", "album", i=mbid)
        return AudioDBAlbum.model_validate(albums[0]) if albums else None

    def discography(self, artist: str) -> List[AudioDBDiscographyEntry]:
        """Album names and release years. The API sends no album ID here; use
        :meth:`search_album` for the full records."""
        items = self._items("discography.php", "album", s=artist)
        return [AudioDBDiscographyEntry.model_validate(a) for a in items]

    # ------------------------------------------------------------------
    # Track
    # ------------------------------------------------------------------

    def search_track(self, artist: str, title: str) -> List[AudioDBTrack]:
        items = self._items("searchtrack.php", "track", s=artist, t=title)
        return [AudioDBTrack.model_validate(t) for t in items]

    def get_track(self, audiodb_id: str) -> Optional[AudioDBTrack]:
        tracks = self._items("track.php", "track", h=audiodb_id)
        return AudioDBTrack.model_validate(tracks[0]) if tracks else None

    def get_track_by_mbid(self, mbid: str) -> Optional[AudioDBTrack]:
        tracks = self._items("track-mb.php", "track", i=mbid)
        return AudioDBTrack.model_validate(tracks[0]) if tracks else None
