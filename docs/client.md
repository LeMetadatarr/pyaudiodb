# Query TheAudioDB
<!-- agent-hint
covers: AudioDBClient calls, record fields, errors, rate limit, cache
source: pyaudiodb/client.py, pyaudiodb/models.py, pyaudiodb/transport.py
generated: no
verify: python ../.github/scripts/check_examples.py
see: harvest.md
-->

`AudioDBClient` sends one request for each call.

| Call | Result |
| :--- | :--- |
| `search_artist(name)` | list of `AudioDBArtist` |
| `get_artist(audiodb_id)` | `AudioDBArtist` or `None` |
| `get_artist_by_mbid(mbid)` | `AudioDBArtist` or `None` |
| `search_album(artist, album=None)` | list of `AudioDBAlbum` |
| `get_album(audiodb_id)` | `AudioDBAlbum` or `None` |
| `get_album_by_mbid(mbid)` | `AudioDBAlbum` or `None` |
| `search_track(artist, title)` | list of `AudioDBTrack` |
| `get_track(audiodb_id)` | `AudioDBTrack` or `None` |
| `get_track_by_mbid(mbid)` | `AudioDBTrack` or `None` |
| `discography(artist)` | list of `AudioDBDiscographyEntry` |

`mbid` is a MusicBrainz ID. The free key gets shorter lists than a premium key. The [API guide](https://www.theaudiodb.com/free_music_api) gives the limit of each end point.

```python
from pyaudiodb import AudioDBClient

client = AudioDBClient()
album = client.search_album("daft punk", "Homework")[0]
print(album.id, album.name, album.year, album.release_format)
track = client.search_track("coldplay", "yellow")[0]
print(track.album, track.track_number, track.duration_seconds)
entry = client.discography("coldplay")[0]
print(entry.name, entry.year)
```

```text
2112973 Homework 1997 Album
Parachutes 5 269.24
Moon Music 2024
```

## Key

`AudioDBClient(api_key="your-key", requests_per_minute=100)` uses your own key and its limit. The default is the free key `123`.

The key is a part of each address. Error texts, log lines and cache files show `***` in its place, and the free key stays readable. The attributes `error.request.url` and `error.response.url` hold the real address. A cache file of release 0.1.5a1 or an earlier one can hold the key: `pyaudiodb.transport.clear()` removes all cache files.

## Records

Each ID is a string. A field that the API does not give is `None`.

| Record | Fields |
| :--- | :--- |
| `AudioDBDiscographyEntry` | `name`, `year`. The API gives no album ID here. |
| `AudioDBArtist` | `id`, `name`, `label`, `label_id`, `genre`, `style`, `mood`, `biography`, `country`, `country_code`, `formed_year`, `gender`, `members`, `thumb_url`, `logo_url`, `fanart_url`, `musicbrainz_id` |
| `AudioDBAlbum` | `id`, `artist_id`, `label_id`, `name`, `artist`, `year`, `genre`, `style`, `label`, `release_format`, `description`, `thumb_url`, `back_url`, `score`, `musicbrainz_id`, `musicbrainz_artist_id`, `wikidata_id`, `discogs_id`, `allmusic_id` |
| `AudioDBTrack` | `id`, `album_id`, `artist_id`, `title`, `artist`, `album`, `track_number`, `duration_ms`, `genre`, `mood`, `style`, `theme`, `description`, `thumb_url`, `music_vid_url`, `music_vid_director`, `music_vid_company`, `music_vid_views`, `score`, `musicbrainz_id`, `musicbrainz_album_id`, `musicbrainz_artist_id` |

`AudioDBTrack` also has the property `duration_seconds`.

## Errors

A call returns an empty list or `None` only when the API has no match. A failure raises an exception.

| Failure | Exception |
| :--- | :--- |
| Network error or timeout | `requests.RequestException` |
| HTTP error status: 404 for a rejected key, 429 above the limit | `requests.RequestException` |
| Answer that is not JSON | `requests.RequestException` |
| JSON without the expected field | `ValueError` |

The client does not try a request again.

## Rate limit, timeout and proxy

The clients of one process together send one request every 2 seconds, which is the limit of 30 per minute for the free key. A client with `requests_per_minute` has its own spacing.

The timeout is 10 seconds and has no option. The client honours the `HTTP_PROXY` and `HTTPS_PROXY` variables. It takes no session object. `AudioDBClient(user_agent="my-app/1.0")` sets the `User-Agent` header.

## Cache

The cache is off by default.

| Variable | Effect |
| :--- | :--- |
| `PYAUDIODB_HTTP_CACHE` | `1` keeps each HTTP 200 answer in `~/.cache/pyaudiodb/http`. A path sets another folder. |
| `PYAUDIODB_HTTP_CACHE_TTL` | Seconds that an answer stays valid. The default is `86400`. `0` sets no expiry. |

---
[← Prev](index.md) · [Home](index.md) · [Next →](harvest.md)
