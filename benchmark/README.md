# benchmark/

| File | What it is |
|---|---|
| `score.py` | Engine-agnostic scorer: strict and fair scores, error classes, error lists. Standard library only. |
| `rules.txt` | The judgment rules used for the published results (`[same]`, `[rare]`, `[drop]`, `[honest]`, `[real]`, `[not_taiwan]`, `[settings]`). Personal names from the source texts are kept in a private file. |

The full design is in [../docs/benchmark.md](../docs/benchmark.md).

**To score your own input method:** produce `outputs/<your-system>.json` for the same sentences and run `score.py`. The test sentences come from copyrighted award collections and are not in this repository. Open an issue if you want to run your system on them; we can run it for you or share the sentence list privately for research use.
