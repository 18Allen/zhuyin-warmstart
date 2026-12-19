**English** | [繁體中文](README.zh-TW.md)

# zhuyin-warmstart: a benchmark for Zhuyin input in Taiwan Mandarin, and starters that cut Apple's errors

**How often does the Zhuyin (注音) input method on a Mac pick the wrong characters for real Taiwanese writing, and can a small "starter" reduce that for new users?**

This project builds a benchmark to answer both questions.
- **Real Taiwanese text:** literary-award collections and web text.
- **The keys a person would type:** checked against the Ministry of Education dictionaries.
- **A fair error count:** only mistakes a better input method could avoid. Interchangeable forms (他/她, 臺/台), names, rare words and homophones that need wider context are counted separately.

The first system measured is Apple's built-in Traditional Chinese Zhuyin input, on macOS 27.2.

![Error reduction by starter method](results/error_reduction.png)

## Results (benchmark v1.1, 2026-12-18)

| | Literary text (16,248 sentences) | Web text (5,020 sentences) |
|---|---|---|
| Stock Apple, exact match | 70.3% | 68.1% |
| Stock Apple, fair score (no avoidable error) | 83.8% | 80.5% |
| **Best starter: 96 rows + warm-started model** | **8.8% fewer errors** (fixed 362, broke 131) | **7.0% fewer errors** (fixed 107, broke 38) |
| **Safest starter: 96 rows only** | 5.8% fewer errors (broke 2) | 2.8% fewer errors (broke 0) |

The full table for all 15 configurations is in [results/REPORT.md](results/REPORT.md).

**What the numbers say:**
- **About 16% of literary sentences** still have an avoidable error on a fresh Mac. The errors are a long tail: 87% of the distinct real-error pairs occur only once in 16,248 test sentences. No word list can cover that.
- **Rows** are 96 learned entries for words with 一, each tested on its own. They fix 155 literary sentences and break 2. They're the safe part of a starter.
- **Warm-starting the input method's adaptive language model** with Taiwanese text fixes more but also breaks more: about one sentence broken for every 1.5–2.5 fixed (warm-start alone). The trade-off favors it only when the training text matches the test domain. Boosting known error words alone made things worse.
- **The best combination cuts avoidable errors by 7–9%.** The original goal was a 20–30% reduction, so starters alone don't reach it on general text. Even picking the best of the 15 configurations separately for each sentence would fix only 23% (literary) and 18% (web). That points to context-aware methods rather than bigger word lists.

## Use it yourself

[starter/](starter/) has the materials and step-by-step procedures, from safest to riskiest:

| Route | What you do | Effect in the benchmark |
|---|---|---|
| **A. Type once** | type 30 listed words and pick them | small (fixes 14 test sentences) |
| **B. Add rows** | add 96 learned words to the input method's word database, with a backup | 5.8% fewer avoidable errors on literary text, none broken |
| **C. Warm-start** | pre-train the adaptive language model on Taiwanese text | with B: 8.8% fewer errors, but some sentences break; **untested on a live Mac** |

Routes B and C touch undocumented files, so the repository describes the procedure and gives the word list, but no code that edits Apple's data.

## How the benchmark works

```
award texts / web text ─► sentences ─► Zhuyin readings (MOE-checked) + backup readings
     ─► input method, one configuration at a time ─► backup-reading retry ─► error classes ─► report
```

The full design is in [docs/benchmark.md](docs/benchmark.md).

1. **Data:** train and test never share a source. Literary text is split by city, web text by file.
2. **Readings:** a wrong input would blame the input method for our mistake. Every word's reading is checked against the MOE dictionaries. Common alternative readings are tried before an error is charged (爸爸 typed ㄅㄚˋ ㄅㄚˋ, 亞洲 typed ㄧㄚˇ).
3. **Scoring:** each error span gets one of ten classes in a fixed order, from interchangeable forms to real errors. The rules live in a plain text file, [benchmark/rules.txt](benchmark/rules.txt), reviewed by a native Taiwanese user. The strict exact-match score is always reported alongside.
4. **Reporting:** error reduction relative to stock Apple, plus sentences fixed and broken, because a starter that breaks things is felt even when the net is positive.

## What went wrong along the way

These lessons shaped the benchmark more than any single result:
- **Predicting errors from corpus statistics failed.** A first ranking assumed words missing from an open-source dictionary would also be wrong on Apple. Of the top 157 candidates, Apple got all but 3 right. Measuring errors in context replaced predicting them.
- **Almost half of the exact-match "errors" weren't avoidable errors.** On literary text, 29.7% of sentences differ from the original, but only 16.2% have an error a better input method could avoid. The rest are he/she, variant characters, names, rare words and homophones that need wider context. Ten explicit error classes and a native-speaker review of the 180 most frequent error pairs separate them.
- **The readings we generate move the headline number by up to 1.5 points.** Getting the input right took three versions:
  - **v0 was too kind to Apple.** It chose single-character readings by Apple's own ranking.
  - **v1 was too strict.** It used the dictionary alone and picked archaic readings (與 ㄩˋ, 的是 ㄉㄧˊ ㄕˋ).
  - **v1.1** splits words with a modern vocabulary and only checks readings against the dictionary.

  Stock Apple's fair score on literary text was 83.9%, 82.4% and 83.8% under the three versions. v0's bias and v1's errors pulled in opposite directions. Each fix came from listing the sentences whose result changed between versions and tracing the cause.
- **Gains are small because errors are a long tail.** This is a finding, not a failure. It says where the remaining headroom is.

## Help wanted

Ways to contribute (open an issue):
- **Hand-check readings.** A sample of about 200 sentences with their generated Zhuyin, to measure the remaining reading error rate. Native Taiwanese Mandarin speakers especially welcome.
- **Review error pairs.** Is 熱中/熱衷 interchangeable? Is 四破魚 rare? The judgment rules are one line per pair.
- **Add an input method.** libchewing, McBopomofo, Gboard or your own: anything that maps Zhuyin to a sentence can be scored with `benchmark/score.py`.
- **Add domains.** News, chat and everyday messages are missing, as are openly licensed Taiwanese text sources that could make a fully public test set.
- **Context-aware methods.** Most remaining errors need more than the neighbouring characters to resolve.

## Repository

| Path | Contents |
|---|---|
| `benchmark/score.py` | Engine-agnostic scorer (standard library only) |
| `benchmark/rules.txt` | Judgment rules used for the published results |
| `benchmark/plot.py` | The chart above, from `results/results.csv` |
| `starter/` | Word list and procedures for applying the starter |
| `docs/benchmark.md` | Full design, rules and change log |
| `results/` | Aggregate results: report, CSV, chart |

**Not included:**
- the test sentences: the award collections are copyrighted, and the C4 text is third-party;
- the MOE dictionaries (CC BY-ND 3.0 TW, used for lookup only);
- the tool that drives Apple's engine, which relies on undocumented system interfaces.

The design doc describes how to rebuild the sets from the public sources.

## Privacy and disclaimer

The user test set is one person's typed phrases. Only aggregate counts are published.

This is an independent research project, not affiliated with Apple. All measurements use scratch copies of the input method's data; no user's dictionary is modified.
