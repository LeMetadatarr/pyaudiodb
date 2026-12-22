# AGENTS.md

pyaudiodb is a TheAudioDB client and an artist harvester on harvestkit.

| Path | Content |
| :--- | :--- |
| `pyaudiodb/client.py` | `AudioDBClient` |
| `pyaudiodb/models.py` | the pydantic records |
| `pyaudiodb/transport.py` | rate limit and disk cache of the client |
| `pyaudiodb/harvest/` | `audiodb_artists` and the `pyaudiodb-harvest` command |
| `docs/` | user documentation and the response fixtures |

## Commands

```bash
uv venv
source .venv/bin/activate
uv pip install --prerelease=allow -e ".[test]"
pytest tests/ -q
git clone https://github.com/LeMetadatarr/.github ../.github  # once
python ../.github/scripts/check_examples.py
```

The checker runs the Python examples of the README and the docs against `docs/fixtures/responses.json`, without network.

## Rules

- Do not edit `version.py`.
- Do not send test requests to TheAudioDB. Add a fixture.
- When you change a record field or a client call, change `docs/client.md`. When you change `map_row`, change `docs/dataset.md`.
