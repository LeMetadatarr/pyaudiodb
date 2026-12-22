# Dataset fields
<!-- agent-hint
covers: the fields of one audiodb_artists row and the API field of each
source: pyaudiodb/harvest/audiodb_artists.py (map_row)
generated: no
verify: python ../.github/scripts/check_examples.py
see: harvest.md
-->

The harvester writes one JSON object for each artist to `audiodb_artists.jsonl`. `adb_id` is the unique key. A value has the type that the API gives, which is usually a string or `null`. An artist without an ID or a name gives no row.

| Field | API field |
| :--- | :--- |
| `adb_id` | `idArtist` |
| `mb_id` | `strMusicBrainzID` |
| `name` | `strArtist` |
| `alternate_name` | `strArtistAlternate` |
| `formed_year` | `intFormedYear` |
| `born_year` | `intBornYear` |
| `disbanded_year` | `intDiedYear` |
| `country` | `strCountry` |
| `country_code` | `strCountryCode` |
| `style` | `strStyle` |
| `genre` | `strGenre` |
| `mood` | `strMood` |
| `website` | `strWebsite` |
| `facebook` | `strFacebook` |
| `twitter` | `strTwitter` |
| `biography_en` | `strBiographyEN`, cut to 600 characters. Always empty, see [issue 9](https://github.com/LeMetadatarr/pyaudiodb/issues/9). |
| `members` | `intMembers` |
| `label` | `strLabel` |
| `gender` | `strGender` |
| `logo_url` | `strArtistLogo` |
| `thumb_url` | `strArtistThumb` |
| `banner_url` | `strArtistBanner` |
| `fanart_url` | `strArtistFanart` |

---
[← Prev](harvest.md) · [Home](index.md)
