"""TheAudioDB artist crawler — HTML seed + free JSON API + graph-walk.

Strategy (multi-stage, mirrors the original exactly):
  1. ``seed``  — scrape ``/chart_artists`` for the top popular artist IDs.
  2. ``crawl`` — BFS: pop an ID, fetch ``artist.php?i={id}`` for full
     metadata, then scrape that artist's HTML page for related-artist links
     and enqueue those not yet fetched. Continues until the queue is empty.
  3. ``fill``  — optional (``--fill``): after the graph-walk, sequentially
     probe IDs between the lowest and highest IDs seen so far (+5000), to
     catch artists no page linked to.

The API key is the free key ``123``; ``--api-key`` and
``--requests-per-minute`` set a paid one. A failed request, such as a rejected
key, stops the run, and the next run repeats that step.

The whole crawl is a stateful graph walk (queue + stage), not offset/partition
pagination, so :meth:`fetch` is overridden directly and the cursor carries
the queue/stage/probe-position — same shape as the original's checkpoint.

Like the original, the ``fill`` stage computes its probe range from the
*entire* on-disk dedup set (``min``/``max`` of every id ever harvested, across
restarts): the engine exposes that persisted set as ``self._seen`` during
:meth:`run`, which this scraper unions with the ids seen this process. Cached
``lo``/``hi``/``fill_id`` are still carried in the checkpoint, so a mid-fill
resume reuses the exact bounds.

Run it::

    pyaudiodb-harvest audiodb_artists [--output DIR] [--limit N] [--delay SECS] [--fill]
        [--api-key KEY] [--requests-per-minute N]
"""
from __future__ import annotations

import re
from typing import Any, Deque, Dict, List, Optional
from collections import deque

from harvestkit.engine import PaginatedJSONSource, register, run_cli

from pyaudiodb.client import AudioDBClient

SITE_BASE = "https://www.theaudiodb.com"


def _extract_ids_from_html(html: str) -> List[str]:
    """Extract artist IDs from any AudioDB HTML page."""
    return list(dict.fromkeys(re.findall(r"/artist/(\d+)-", html)))


@register
class AudioDBArtistsSource(PaginatedJSONSource):
    name = "audiodb_artists"
    id_field = "adb_id"
    default_delay = 2.0  # 30 requests a minute, pages and API together

    user_agent = "Mozilla/5.0 (X11; Linux x86_64; rv:120.0) Gecko/20100101 Firefox/120.0"
    accept = "*/*"

    def __init__(self, *, delay: Optional[float] = None) -> None:
        super().__init__(delay=delay)
        self.do_fill = False
        self._seen_ids: set = set()
        self.client = AudioDBClient()

    @classmethod
    def add_cli_arguments(cls, parser) -> None:
        parser.add_argument("--fill", action="store_true",
                            help="After graph-walk, sequentially probe IDs between "
                                 "min..max+5000 (slow)")
        parser.add_argument("--api-key", default="123",
                            help="API key (default: the free key 123)")
        parser.add_argument("--requests-per-minute", type=int,
                            help="limit of a paid key (default: 30)")

    def configure(self, args) -> None:
        self.do_fill = args.fill
        self.client = AudioDBClient(api_key=args.api_key,
                                    requests_per_minute=args.requests_per_minute)
        if args.requests_per_minute:
            self.throttle.min_delay = 60 / args.requests_per_minute

    def session(self):
        if self._session is None:
            try:
                from unblock_requests import CloudflareSession
                s = CloudflareSession()
            except Exception:
                import requests
                s = requests.Session()
            s.headers.update({"User-Agent": self.user_agent, "Accept": self.accept})
            self._session = s
        return self._session

    def initial_cursor(self) -> Dict[str, Any]:
        return {"stage": "seed", "queue": []}

    def map_row(self, a: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        aid = a.get("idArtist")
        name = a.get("strArtist")
        if not aid or not name:
            return None
        return {
            "adb_id": str(aid),
            "mb_id": a.get("strMusicBrainzID"),
            "name": name,
            "alternate_name": a.get("strArtistAlternate"),
            "formed_year": a.get("intFormedYear"),
            "born_year": a.get("intBornYear"),
            "disbanded_year": a.get("intDiedYear"),
            "country": a.get("strCountry"),
            "country_code": a.get("strCountryCode"),
            "style": a.get("strStyle"),
            "genre": a.get("strGenre"),
            "mood": a.get("strMood"),
            "website": a.get("strWebsite"),
            "facebook": a.get("strFacebook"),
            "twitter": a.get("strTwitter"),
            "biography_en": (a.get("strBiography") or "")[:600] or None,
            "members": a.get("intMembers"),
            "label": a.get("strLabel"),
            "gender": a.get("strGender"),
            "logo_url": a.get("strArtistLogo"),
            "thumb_url": a.get("strArtistThumb"),
            "banner_url": a.get("strArtistBanner"),
            "fanart_url": a.get("strArtistFanart"),
        }

    def _html_get(self, url: str) -> Optional[str]:
        """The page text, or ``None`` when the site has no such page."""
        self.throttle.wait()
        resp = self.session().get(url, timeout=20)
        if resp.status_code in (404, 410):
            return None
        resp.raise_for_status()
        return resp.text

    def _track(self, aid: str) -> None:
        if aid.isdigit():
            self._seen_ids.add(int(aid))

    def _fetch_artist_row(self, adb_id: str) -> Optional[Dict[str, Any]]:
        self.throttle.wait()
        artists = self.client._items("artist.php", "artists", i=adb_id)
        return self.map_row(artists[0]) if artists else None

    def fetch(self, cursor: Dict[str, Any]):
        stage = cursor.get("stage", "seed")

        if stage == "seed":
            html = self._html_get(f"{SITE_BASE}/chart_artists")
            seed_ids = _extract_ids_from_html(html or "")
            if not seed_ids:
                raise ValueError(f"no artist links on {SITE_BASE}/chart_artists")
            for sid in seed_ids:
                self._track(sid)
            return [], {"stage": "crawl", "queue": seed_ids}

        if stage == "crawl":
            queue: Deque[str] = deque(cursor.get("queue") or [])
            visited = dict.fromkeys(cursor.get("visited") or [])
            if not queue:
                next_cursor = ({"stage": "fill", "queue": [], "fill_id": 0,
                                "visited": list(visited)}
                               if self.do_fill else None)
                return [], next_cursor

            adb_id = queue.popleft()
            visited[adb_id] = None
            self._track(adb_id)
            row = self._fetch_artist_row(adb_id)

            rows = []
            if row is not None:
                rows.append(row)
                related = _extract_ids_from_html(self._html_get(f"{SITE_BASE}/artist/{adb_id}") or "")
                for rid in related:
                    self._track(rid)
                    if rid not in visited and rid not in queue:
                        queue.append(rid)

            return rows, {"stage": "crawl", "queue": list(queue),
                          "visited": list(visited)}

        if stage == "fill":
            fill_id = int(cursor.get("fill_id", 0))
            lo = cursor.get("lo")
            hi = cursor.get("hi")
            if lo is None or hi is None:
                # Prefer the engine's full persisted id set (every id ever
                # harvested, across restarts) — matching the original, which
                # computed the range from the whole on-disk dedup set. Fall
                # back to ids seen this process if the engine set is absent.
                persisted = set()
                for s in getattr(self, "_seen", set()) or set():
                    try:
                        persisted.add(int(s))
                    except (TypeError, ValueError):
                        continue
                pool = persisted | self._seen_ids
                if pool:
                    lo = fill_id or min(pool)
                    hi = max(pool) + 5000
                else:
                    lo, hi = 100000, 200000
            probe_id = fill_id if fill_id >= lo else lo

            if probe_id >= hi:
                return [], None

            visited = cursor.get("visited") or []
            row = None
            if str(probe_id) not in visited and str(probe_id) not in self._seen:
                row = self._fetch_artist_row(str(probe_id))
            rows = [row] if row is not None else []
            return rows, {"stage": "fill", "queue": [], "fill_id": probe_id + 1,
                          "lo": lo, "hi": hi, "visited": visited}

        return [], None


if __name__ == "__main__":
    raise SystemExit(run_cli(AudioDBArtistsSource))
