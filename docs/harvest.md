# The harvester
<!-- agent-hint
covers: the audiodb_artists harvester, its options, stages, defects and publication
source: pyaudiodb/harvest/__init__.py, pyaudiodb/harvest/audiodb_artists.py
generated: no
verify: python ../.github/scripts/check_examples.py
see: dataset.md
-->

`audiodb_artists` collects artist records. It runs on [harvestkit](https://github.com/LeMetadatarr/harvestkit).

Do not run it for data:

- It asks the API with the key `2`, which answers HTTP 404. It collects no rows and logs no error ([issue 4](https://github.com/LeMetadatarr/pyaudiodb/issues/4)).
- It finds artist IDs on pages of the website. The terms of use forbid that ([issue 8](https://github.com/LeMetadatarr/pyaudiodb/issues/8)).
- The crawl does not end when two artists link to each other ([issue 5](https://github.com/LeMetadatarr/pyaudiodb/issues/5)).

## Commands

```bash
pyaudiodb-harvest --list
```

`pyaudiodb-harvest audiodb_artists --help` shows these options.

| Option | Effect |
| :--- | :--- |
| `--output DIR` | Folder for the rows and the checkpoint. The default is `~/.cache/metadatarr/scrapers`. |
| `--delay SECS` | Seconds between requests. The default is 1. |
| `--limit N` | Stop when the dataset has N rows. `0` sets no limit. |
| `--fill` | After the crawl, try each ID from the lowest ID found to 5000 above the highest. |
| `-v` | Show debug messages. |

## Stages

1. `seed` reads the artist IDs on the chart page of the website.
2. `crawl` reads each artist from the API, then reads the website page of the artist for related IDs.
3. `fill` runs only with `--fill`.

The checkpoint `audiodb_artists_checkpoint.json` holds the stage and the queue. A second run on the folder of a completed run fails ([harvestkit issue 4](https://github.com/LeMetadatarr/harvestkit/issues/4)).

The extra `stealth` installs `unblock_requests`, and the harvester then sends its requests through the `CloudflareSession` class of that package. The class imitates the TLS connection of a Chrome browser only when `curl_cffi` is also installed. The extra does not install `curl_cffi`.

## Publication

There is no upload command here. The harvester collects no rows, and the terms of TheAudioDB give no data licence that lets you publish the records.

---
[← Prev](client.md) · [Home](index.md) · [Next →](dataset.md)
