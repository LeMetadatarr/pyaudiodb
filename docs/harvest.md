# Run a harvest
<!-- agent-hint
covers: the audiodb_artists harvester, its options, stages, errors and publication
source: pyaudiodb/harvest/__init__.py, pyaudiodb/harvest/audiodb_artists.py
generated: no
verify: python ../.github/scripts/check_examples.py
see: dataset.md
-->

`audiodb_artists` collects artist records. It runs on [harvestkit](https://github.com/LeMetadatarr/harvestkit). It reads artist IDs from pages of the TheAudioDB website, and each artist record from the API. The tests use made-up pages, and no run on the live website is recorded.

## Commands

```bash
pyaudiodb-harvest --list
```

```bash
pyaudiodb-harvest audiodb_artists --output data --limit 50
```

| Option | Default | Effect |
| :--- | :--- | :--- |
| `--output DIR` | `~/.cache/metadatarr/scrapers` | Folder of the rows and the checkpoint |
| `--delay SECS` | `2` | Minimum time between requests of the harvester |
| `--limit N` | `0` (no limit) | Stop when the file has `N` rows |
| `--fill` | off | After the crawl, try each ID from the lowest ID found to 5000 above the highest, see [Resume and errors](#resume-and-errors) |
| `--api-key KEY` | `123` | Your own API key |
| `--requests-per-minute N` | not set | Limit of a paid key. It replaces `--delay`. |
| `-v` | off | Debug messages |

The API calls keep the 30 requests per minute of the free key, also with a shorter `--delay`, unless you give `--requests-per-minute`.

## Stages

1. `seed` reads the artist IDs on the chart page of the website.
2. `crawl` reads each artist from the API, then reads the website page of the artist for related IDs. It reads each ID one time.
3. `fill` runs only with `--fill`.

## Resume and errors

The checkpoint `audiodb_artists_checkpoint.json` holds the stage and the queue. Run the same command to continue.

A failed request stops the run with an exception, for example for a rejected key or HTTP 429. The next run repeats that step. A chart page without artist links also stops the run. An artist that the API does not have gives no row.

After a complete harvest, a run fetches nothing and names the file to delete, whatever options you give. So give `--fill` before the harvest completes. To use it later, delete the checkpoint and run with `--fill`: the crawl runs again from the start, and `fill` follows. With harvestkit older than 0.1.3a1, that run fails ([harvestkit issue 4](https://github.com/LeMetadatarr/harvestkit/issues/4)).

`--refresh` collects all again and replaces the dataset. When rows of the old file are not in the new one, the old file stays as `audiodb_artists.jsonl.kept-1`, or the next free number, with a warning. An artist can be missing because a page of the crawl had no links.

## Stealth extra

The extra `stealth` installs `unblock_requests`, and the harvester then reads the website pages through the `CloudflareSession` class of that package. The class imitates the TLS connection of a Chrome browser only when `curl_cffi` is also installed. The extra does not install `curl_cffi`.

## Publish to Hugging Face

The `hf` extra installs the publisher of harvestkit. `--dry-run` builds the dataset and uploads nothing.

```bash
uv pip install --prerelease=allow ".[hf]"
python -m harvestkit.publish --name audiodb_artists --output data --dry-run
```

An upload needs `--license`. The data label is CC BY-NC-SA 4.0. It is a label for the data, not for the code:

```bash
python -m harvestkit.publish --name audiodb_artists --output data --license cc-by-nc-sa-4.0 --source-name TheAudioDB --source-url https://www.theaudiodb.com
```

The command uploads a private dataset to `LeData/media-metadata-audiodb-artists`.

---
[← Prev](client.md) · [Home](index.md) · [Next →](dataset.md)
