# pyaudiodb documentation
<!-- agent-hint
covers: the reading order of the docs and one line for each page
source: docs/
generated: no
verify: diff <(ls docs/*.md | grep -v index.md | xargs -n1 basename | sort) <(grep -o '([a-z0-9-]*\.md)' docs/index.md | tr -d '()' | sort -u)
see: ../README.md
-->

pyaudiodb reads music metadata from TheAudioDB.

To install it and make a first request, see the [quickstart](../README.md#quickstart).

## Pages

| Page | What you get there |
| :--- | :--- |
| [Query TheAudioDB](client.md) | Each client call, its result, errors, limits and cache |
| [The harvester](harvest.md) | What it does, its options, its defects and publication |
| [Dataset fields](dataset.md) | The name and source of each harvested field |
