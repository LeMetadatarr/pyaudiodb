# pyaudiodb
<!-- agent-hint
covers: what pyaudiodb is, how to install it and one first request
source: pyaudiodb/client.py, pyaudiodb/harvest/audiodb_artists.py, pyproject.toml
generated: no
verify: python ../.github/scripts/check_examples.py
see: docs/index.md
-->

pyaudiodb is a Python client for the [TheAudioDB API](https://www.theaudiodb.com/free_music_api). It searches artists, albums and tracks and returns typed records. It also harvests artist records into a JSONL file.

It uses the v1 API with the free key `123`, or with your own key. It has no call for the v2 API, charts, playlists or music video lists.

You are responsible for the terms of [TheAudioDB](https://www.theaudiodb.com/docs_terms_of_use.php).

## Install

You need Python 3.11 or later. pyaudiodb is not on PyPI. Install from a clone.

```bash
git clone https://github.com/LeMetadatarr/pyaudiodb
cd pyaudiodb
uv venv
source .venv/bin/activate
uv pip install --prerelease=allow .
```

Use harvestkit 0.1.3a1 or later. `pyproject.toml` also accepts older versions, and with those a second run of a completed harvest fails.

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
| [Run a harvest](docs/harvest.md) | Commands, options, stages, errors and publication |
| [Dataset fields](docs/dataset.md) | The fields of each harvested row |

## License

Apache-2.0
