"""Key 123, a crawl that ends, and failures that stop the run.

No network: synthetic pages, and the adapter's parent ``send`` for the API.
"""
from __future__ import annotations

import json
from urllib.parse import parse_qs, urlsplit

import pytest
import requests
from harvestkit.engine import run_cli

from pyaudiodb import transport
from pyaudiodb.harvest.audiodb_artists import AudioDBArtistsSource

# Two artists that link to each other and to themselves.
LINKS = '<a href="/artist/111-a">a</a><a href="/artist/222-b">b</a>'


@pytest.fixture
def site(monkeypatch):
    class Site:
        status = 200
        chart = LINKS
        pages = 200
        asked: list = []

    Site.asked = []

    def send(adapter, request, **kwargs):
        parts = urlsplit(request.url)
        Site.asked.append(request.url)
        assert len(Site.asked) < 20, "the crawl does not end"
        response = requests.Response()
        response.url = request.url
        if parts.path.startswith("/api/"):
            i = parse_qs(parts.query)["i"][0]
            response.status_code = Site.status if "/123/" in parts.path else 404
            artists = [{"idArtist": i, "strArtist": "n" + i}]
            response._content = json.dumps({"artists": artists}).encode()
        else:
            response.status_code = Site.pages
            text = Site.chart if parts.path == "/chart_artists" else LINKS
            response._content = text.encode()
        return response

    monkeypatch.delenv("PYAUDIODB_HTTP_CACHE", raising=False)
    monkeypatch.setattr(requests.adapters.HTTPAdapter, "send", send)
    monkeypatch.setattr(transport._GLOBAL_LIMITER, "_sleep", lambda s: None)
    monkeypatch.setattr(AudioDBArtistsSource, "session", lambda self: requests.Session())
    return Site


def harvest(tmp_path, *args):
    run_cli(AudioDBArtistsSource, ["--output", str(tmp_path), "--delay", "0", *args])
    path = tmp_path / "audiodb_artists.jsonl"
    return [json.loads(line) for line in path.read_text().splitlines()]


def test_each_artist_is_fetched_once_and_the_crawl_ends(site, tmp_path):
    rows = harvest(tmp_path)

    assert [r["adb_id"] for r in rows] == ["111", "222"]
    api = [u for u in site.asked if "/api/" in u]
    assert [u.split("/json/")[1] for u in api] == [
        "123/artist.php?i=111", "123/artist.php?i=222"]


@pytest.mark.parametrize("status", [404, 429, 500])
def test_an_api_error_stops_the_run_and_the_next_run_repeats_it(site, tmp_path, status):
    site.status = status
    with pytest.raises(requests.HTTPError):
        harvest(tmp_path)

    site.status = 200
    assert [r["adb_id"] for r in harvest(tmp_path)] == ["111", "222"]


def test_a_rejected_key_stops_the_run(site, tmp_path):
    with pytest.raises(requests.HTTPError):
        harvest(tmp_path, "--api-key", "nope")


@pytest.mark.parametrize("pages, chart, error", [
    (500, LINKS, requests.HTTPError),
    (200, "<p>checking your browser</p>", ValueError),
])
def test_a_failed_chart_page_is_not_an_empty_harvest(site, tmp_path, pages, chart, error):
    site.pages, site.chart = pages, chart
    with pytest.raises(error):
        harvest(tmp_path)
