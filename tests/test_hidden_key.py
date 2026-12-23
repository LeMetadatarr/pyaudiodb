"""The API key is part of the address (``/json/<key>/``) and stays out of texts, logs and cache files.
No request leaves this machine."""
import base64
import hashlib
import json
import logging
import threading
import traceback
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest
import requests

from pyaudiodb import AudioDBClient, transport

KEY = "DUMMY55501"


@pytest.fixture
def server(monkeypatch, caplog):
    monkeypatch.delenv("PYAUDIODB_HTTP_CACHE", raising=False)
    caplog.set_level(logging.DEBUG)

    class Handler(BaseHTTPRequestHandler):
        asked = []

        def do_GET(self):
            self.asked.append(self.path)
            body = b'{"artists": null}'
            self.send_response(200 if "s=ok" in self.path else 404)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    http = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=http.serve_forever, daemon=True).start()
    http.base, http.asked = f"http://127.0.0.1:{http.server_port}/api/v1/json", Handler.asked
    yield http
    http.shutdown()
    http.server_close()


def client(base, key=KEY):
    c = AudioDBClient(api_key=key, requests_per_minute=60_000)
    c._base = f"{base}/{key}"
    c._session.trust_env = False
    return c


def everything(exc):
    text = "".join(traceback.format_exception(exc))
    while exc:
        text += repr(exc) + str(exc)
        exc = exc.__cause__ or exc.__context__
    return text


def test_a_refused_connection_does_not_show_the_key(server, caplog):
    with pytest.raises(requests.ConnectionError) as raised:
        client("http://127.0.0.1:1/api/v1/json").search_artist("x")
    assert KEY not in everything(raised.value) + caplog.text
    assert "/api/v1/json/***/search.php?s=x" in str(raised.value)
    assert KEY in raised.value.request.url, "the real address stays in the attribute"
    assert "refused" in str(raised.value.args[0].reason)


def test_an_http_error_does_not_show_the_key(server, caplog):
    with pytest.raises(requests.HTTPError, match=r"404 Client Error: .*/json/\*\*\*/search\.php\?s=x") as raised:
        client(server.base).search_artist("x")
    assert KEY not in everything(raised.value) + caplog.text
    assert KEY in raised.value.response.url and raised.value.response.status_code == 404


def test_an_answer_that_is_not_json_does_not_show_the_key(server, caplog, monkeypatch):
    monkeypatch.setattr(requests.Response, "content", b"<html>")
    with pytest.raises(requests.JSONDecodeError) as raised:
        client(server.base).search_artist("ok")
    assert KEY not in everything(raised.value) + caplog.text


def test_the_free_key_stays_readable(server, caplog):
    with pytest.raises(requests.HTTPError, match="/json/123/search.php"):
        client(server.base, "123").search_artist("x")
    assert "/json/123/search.php" in caplog.text


def test_a_key_that_starts_like_the_free_one_is_hidden(server):
    with pytest.raises(requests.HTTPError, match=r"/json/\*\*\*/"):
        client(server.base, "12345").search_artist("x")


def test_the_log_and_the_cache_file_do_not_hold_the_key(server, caplog, monkeypatch, tmp_path):
    monkeypatch.setenv("PYAUDIODB_HTTP_CACHE", str(tmp_path))
    c = client(server.base)
    assert c.search_artist("ok") == c.search_artist("ok") == []
    assert server.asked == [f"/api/v1/json/{KEY}/search.php?s=ok"], "the second answer is from the cache"
    [file] = tmp_path.iterdir()
    assert KEY not in caplog.text + file.read_text()
    for line in ("http_cache MISS http", "http_cache HIT  http", '"GET /api/v1/json/***/search.php?s=ok HTTP/1.1" 200'):
        assert line in caplog.text


def test_a_cache_file_of_an_earlier_release_is_read(server, monkeypatch, tmp_path):
    """Its name is the SHA-1 of the method and the real address, and it holds the address."""
    monkeypatch.setenv("PYAUDIODB_HTTP_CACHE", str(tmp_path))
    monkeypatch.setenv("PYAUDIODB_HTTP_CACHE_TTL", "0")
    url = f"{server.base}/{KEY}/search.php?s=ok"
    entry = {"ts": 1, "status_code": 200, "headers": {}, "encoding": "utf-8", "url": url,
             "content_b64": base64.b64encode(b'{"artists": [{"idArtist": "7", "strArtist": "Old"}]}').decode()}
    (tmp_path / (hashlib.sha1(f"GET{url}".encode()).hexdigest() + ".json")).write_text(json.dumps(entry))
    [artist] = client(server.base).search_artist("ok")
    assert artist.name == "Old" and server.asked == []


def test_a_cached_reply_has_the_real_address(server, monkeypatch, tmp_path):
    monkeypatch.setenv("PYAUDIODB_HTTP_CACHE", str(tmp_path))
    c = client(server.base)
    c.search_artist("ok")
    url = f"{server.base}/{KEY}/search.php?s=ok"
    assert c._session.get(url).url == url and len(server.asked) == 1


def test_a_log_line_without_a_key_does_not_change():
    record = logging.LogRecord("urllib3.connectionpool", logging.DEBUG, "", 0, "%s://%s", ("https", "x.org"), None)
    assert all(f.filter(record) for f in logging.getLogger("urllib3.connectionpool").filters)
    assert record.args == ("https", "x.org") and transport.hide_key("https://x.org/a?b=c") == "https://x.org/a?b=c"
