# pyaudiodb
<!-- agent-hint
covers: what pyaudiodb is, how to install it and one first request
source: pyaudiodb/client.py, pyaudiodb/harvest/audiodb_artists.py, pyproject.toml
generated: no
verify: python ../.github/scripts/check_examples.py
see: docs/index.md
-->

pyaudiodb is a Python client for the [TheAudioDB API](https://www.theaudiodb.com/free_music_api). It searches artists, albums and tracks and returns typed records. It also holds a harvester for artist records. The harvester collects no rows: see [issue 4](https://github.com/LeMetadatarr/pyaudiodb/issues/4).

The client uses the free key `123` of the v1 API. It has no option for a premium key, and no call for the v2 API, charts, playlists or music video lists.

## Terms

The [TheAudioDB terms of use](https://www.theaudiodb.com/docs_terms_of_use.php) say:

- "You can scrape, copy and modify any content returned from the API, as long as you use the official end points."
- "Please do not scrape our website."
- "You may use our API to lookup data and artwork for your development projects. You cannot publish apps to an appstore unless you are a paid subscriber."
- "You cannot resell our API in any way without specific permission."
- "You cannot use third-party content in the API unless you have the owner's permission or are legally permitted to do so."

The terms give no open data licence. The [API guide](https://www.theaudiodb.com/free_music_api) limits a free user to 30 requests per minute.

## Install

You need Python 3.11 or later. pyaudiodb is not on PyPI. Install from a clone.

```bash
git clone https://github.com/LeMetadatarr/pyaudiodb
cd pyaudiodb
uv venv
source .venv/bin/activate
uv pip install --prerelease=allow .
```

## Quickstart

```python
from pyaudiodb import AudioDBClient

artist = AudioDBClient().search_artist("daft punk")[0]
print(artist.name, artist.formed_year, artist.country_code, artist.genre)
```

```text
Daft Punk 1992 FR House
```

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Documentation index](docs/index.md) | The reading order |
| [Query TheAudioDB](docs/client.md) | Each client call, its result, errors, limits and cache |
| [The harvester](docs/harvest.md) | What it does, its options and its defects |
| [Dataset fields](docs/dataset.md) | The fields of each harvested row |

## License

Apache-2.0
