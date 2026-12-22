"""Failures raise, only a true empty answer is empty, and requests are spaced.

No network: the adapter's parent ``send`` is replaced by synthetic answers.
"""
from __future__ import annotations

import pytest
import requests

from pyaudiodb import AudioDBClient, transport


@pytest.fixture
def api(monkeypatch):
    """Answer each request with ``api.answer``; record URLs and waits."""

    class Api:
        answer = (200, '{"artists": null}')
        urls: list = []
        slept: list = []

    Api.urls, Api.slept = [], []
    clock = [1000.0]

    def send(adapter, request, **kwargs):
        Api.urls.append(request.url)
        if isinstance(Api.answer, Exception):
            raise Api.answer
        response = requests.Response()
        response.status_code, text = Api.answer
        response._content = text.encode()
        response.url = request.url
        return response

    def sleep(seconds):
        Api.slept.append(seconds)
        clock[0] += seconds

    monkeypatch.delenv("PYAUDIODB_HTTP_CACHE", raising=False)
    monkeypatch.setattr(requests.adapters.HTTPAdapter, "send", send)
    monkeypatch.setattr(transport.time, "monotonic", lambda: clock[0])
    monkeypatch.setattr(transport._GLOBAL_LIMITER, "_time", lambda: clock[0])
    monkeypatch.setattr(transport._GLOBAL_LIMITER, "_sleep", sleep)
    monkeypatch.setattr(transport._GLOBAL_LIMITER, "_last", {})
    return Api


@pytest.mark.parametrize("answer, error", [
    (requests.ConnectionError("down"), requests.ConnectionError),
    ((429, ""), requests.HTTPError),
    ((500, ""), requests.HTTPError),
    ((404, '{"Message":"Not found"}'), requests.HTTPError),  # rejected key
    ((200, "<html>"), requests.JSONDecodeError),
    ((200, '{"Message":"Not found"}'), ValueError),
])
def test_a_failure_raises(api, answer, error):
    api.answer = answer
    with pytest.raises(error):
        AudioDBClient().search_artist("x")


def test_no_match_is_empty(api):
    client = AudioDBClient()
    assert client.search_artist("x") == []
    assert client.get_artist("1") is None


def test_discography_has_names_and_years(api):
    api.answer = (200, '{"album":[{"strAlbum":"Moon Music","intYearReleased":"2024"}]}')
    [album] = AudioDBClient().discography("coldplay")
    assert (album.name, album.year) == ("Moon Music", 2024)


def test_free_key_and_thirty_requests_a_minute_across_clients(api):
    AudioDBClient().search_artist("a")
    AudioDBClient().search_artist("b")
    assert "/api/v1/json/123/search.php" in api.urls[0]
    assert api.slept == [2.0]


def test_paid_key_sets_its_own_spacing(api, monkeypatch):
    slept = []
    monkeypatch.setattr(transport.HostRateLimiter.__init__, "__defaults__",
                        (0.0, None, lambda: 5.0, slept.append))
    client = AudioDBClient(api_key="paid", requests_per_minute=100)
    client.search_artist("a")
    client.search_artist("b")
    assert "/api/v1/json/paid/" in api.urls[0]
    assert slept == [pytest.approx(0.6)]
