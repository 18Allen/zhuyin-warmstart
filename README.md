**English** | [繁體中文](README.zh-TW.md)

# zhuyin-warmstart: a benchmark for Zhuyin input in Taiwan Mandarin, and starters that cut Apple's errors

**How often does the Zhuyin (注音) input method on a Mac pick the wrong characters for real Taiwanese writing, and can a small "starter" reduce that for new users?**

This project builds a benchmark to answer both questions.
- **Real Taiwanese text:** literary-award collections, web text and news.
- **The keys a person would type:** checked against the Ministry of Education dictionaries.
- **A fair error count:** only mistakes a better input method could avoid. Interchangeable forms (他/她, 臺/台), names, rare words and homophones that need wider context are counted separately.

The first system measured is Apple's built-in Traditional Chinese Zhuyin input on my Mac (macOS 27.2), in a fresh state with no personal learning history.

![Error reduction by starter method](results/error_reduction.png)

## Results (benchmark v1.2, 2026-12-27)

| | Literary text (16,248 sentences) | Web text (5,020) | News (18,200) |
|---|---|---|---|
| Stock Apple, exact match | 70.3% | 68.1% | 75.7% |
| Stock Apple, fair score (no avoidable error) | 83.8% | 80.5% | 85.0% |
| **Safest starter: the published 96 rows** (the 一 tone shortcut) | 5.8% fewer errors (broke 2) | 2.8% fewer (broke 0) | 2.7% fewer (broke 2) |
| Draft list, 205 rows | 6.9% fewer (broke 6) | 4.4% fewer (broke 0) | 5.3% fewer (broke 4) |
| **187 rows + model warm-started on literary and web text** | **9.9% fewer** (fixed 393, broke 133) | **8.7% fewer** (fixed 123, broke 38) | 6.3% fewer (fixed 341, broke 170) |
| **205 rows + model warm-started on news** | 5.5% fewer (fixed 320, broke 175) | 3.4% fewer (fixed 100, broke 67) | **16.6% fewer** (fixed 618, broke 165) |

Every configuration is in [results/REPORT.md](results/REPORT.md).

**What the numbers say:**
- **A warm-start only helps text like the text it was trained on.** Trained on news, the model alone removes 11.2% of news errors but makes literary and web text slightly worse (0.6% more errors each). Trained on literary and web text, it removes 4–5% there and 1.8% on news. So a useful warm-start should come from the kind of text the user writes, not from one general corpus. Feeding that text first and general text after it helped on all three test sets (news 9.5%, literary 2.7%, web 2.0% fewer errors). The 11.2% news result is a best case: its training and test articles are different, but come from the same outlet and years.
- **Rows carry over to every kind of text and rarely break anything:** at most 6 sentences broken per test set.
- **About 16% of literary sentences** still have an avoidable error on a fresh Mac. The errors are a long tail: 87% of the distinct real-error pairs occur only once in 16,248 test sentences. No word list can cover that.
- **What the published rows do.** The 96 rows are words containing 一 (一般, 一樣, 在一起 …), added to the input method's learned-word list under the reading most people actually type. That reading has 一 in its base tone ㄧ, not the tone-changed ㄧˊ/ㄧˋ: 一旦 is typed ㄧ ㄉㄢˋ, not ㄧˊ ㄉㄢˋ. Apple's dictionary has these words only under the tone-changed reading, so typing ㄧ ㄅㄢ gives 一班.

  The rows make the input method **forgiving of this common tone shortcut**: even with the "wrong" tone, it still finds the more likely word. Each row was tested on its own; together they fix 155 literary sentences and break 2.
- **What they don't do.** They cover only the 一 tone shortcut. They don't touch the errors Apple makes when you type the **correct** tones, which are most of the remaining errors. Read the row numbers above as a typing-convenience gain, not as a fix for Apple's word choice in general.
- **Warm-starting the input method's adaptive language model** with Taiwanese text fixes more but also breaks more: about one sentence broken for every 1.3–2.8 fixed with the best training texts (warm-start alone), and more broken than fixed when the text doesn't match. Boosting known error words alone made things worse.
- **The warm-start is not limited to 一.** With the 96 rows and the literary and web warm-start, about half of the fixes on literary text are other errors decided by nearby words: 為求酒放 → 為求久放, 疾病香柏者 → 疾病相搏者, 失陪機構 → 師培機構. It also causes nearly all the broken sentences.
- **The next version of `rows.tsv` is drafted, not published.** 109 new rows were mined from errors in the training text. Each was tested alone on held-out sentences and kept only if it fixed at least one and broke none. They cover:
  - **words Apple is missing:** 勉強 typed correctly gives 免搶, 縱橫 gives 從衡, 壅塞 gives 擁色;
  - **wrong defaults between two real words:** 家具 → 加劇;
  - **other tone shortcuts:** 進一步 → 近一步;
  - **phrases where context decides:** 不一樣 → 不壹樣.

  Reading the list by hand showed the automatic test isn't enough. About a third of the new rows are scraps, or teach a wrong form: one came from a typo in the source text and would change the correct 另一方面. The list will be published after a native-speaker review; the draft's scores above are for all 205 rows, before that review.

  Context errors on single characters (妻 → 七, 前 → 錢) are beyond what rows can fix safely.
- **The best combinations cut avoidable errors by 9–10% on literary and web text and 17% on news.** The original goal was a 20–30% reduction, so starters alone don't reach it. Even picking the best of the first 15 configurations separately for each sentence would fix only 23% (literary) and 18% (web). That points to context-aware methods rather than bigger word lists.

## Use it yourself

[starter/](starter/) has the materials and step-by-step procedures, from safest to riskiest:

| Route | What you do | Effect in the benchmark |
|---|---|---|
| **A. Type once to change the default** | type 30 listed words and pick them | small (fixes 14 test sentences) |
| **B. Add rows** | add 96 learned words to the input method's word database, with a backup | 5.8% fewer avoidable errors on literary text (the 一 tone shortcut), 2 sentences broken |
| **C. Warm-start** | pre-train the adaptive language model on text like what you write | with B: 8.8% fewer errors on literary text, but some sentences break; **untested on a live Mac** ([what this means](#appendix-what-tested-offline-and-live-mean)) |

Routes B and C touch undocumented files, so the repository describes the procedure and gives the word list, but no code that edits Apple's data.

## How the benchmark works

```
award texts / web text / news ─► sentences ─► Zhuyin readings (MOE-checked) + backup readings
     ─► input method, one configuration at a time ─► backup-reading retry ─► error classes ─► report
```

The full design is in [docs/benchmark.md](docs/benchmark.md).

1. **Data:** train and test never share a document. Literary text is split by city, web text by file, and news by article (one outlet, so its train and test text are closer to each other).
2. **Readings:** a wrong input would blame the input method for our mistake. Every word's reading is checked against the MOE dictionaries. Common alternative readings are tried before an error is charged (爸爸 typed ㄅㄚˋ ㄅㄚˋ, 亞洲 typed ㄧㄚˇ).
3. **Scoring:** each error span gets one of ten classes in a fixed order, from interchangeable forms to real errors. The rules live in a plain text file, [benchmark/rules.txt](benchmark/rules.txt), reviewed by a native Taiwanese user. The strict exact-match score is always reported alongside.
4. **Reporting:** error reduction relative to stock Apple, plus sentences fixed and broken, because a starter that breaks things is felt even when the net is positive.

## What went wrong along the way

These lessons shaped the benchmark more than any single result:
- **Guessing errors from word lists failed.** Our first plan ranked words to add by corpus frequency, assuming that words missing from an open-source Zhuyin dictionary (libchewing) would also be wrong on Apple. When we typed the top 157 into Apple's engine, it got all but 3 right. So we switched from predicting errors to measuring them: run real sentences through the engine and see what comes out wrong.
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
- **Review error pairs.** Is 熱中/熱衷 interchangeable? Are some words in `rules.txt` too rare? The judgment rules are one line per pair.
- **Add an input method.** libchewing, McBopomofo, Gboard or your own: anything that maps Zhuyin to a sentence can be scored with `benchmark/score.py`.
- **Add domains.** Chat and everyday messages are missing, as are openly licensed Taiwanese text sources that could make a fully public test set.
- **Context-aware methods.** Most remaining errors (e.g. 在/再) need more than the neighbouring characters to resolve. From what we found so far, this seems impossible without modifying Apple's input engine itself.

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
- the test sentences: the award collections and the news articles (PTS, 公視新聞網) are copyrighted, and the C4 text is third-party;
- the MOE dictionaries (CC BY-ND 3.0 TW, used for lookup only);
- the tool that drives Apple's engine, which relies on undocumented system interfaces.

The design doc describes how to rebuild the sets from the public sources.

## Privacy and disclaimer

The user test set is one person's typed phrases. Only aggregate counts are published.

## Appendix: what "tested offline" and "live" mean

Every number in this repository comes from **offline** runs. "Live" means the real input method running on a Mac, with its own files, its own saving and restarting, and a person typing.

**What we did offline**
1. **The harness.** A small program of ours loads the same conversion engine the Zhuyin input method uses. It runs in a sandbox with a fake home folder and empty scratch copies of the learning data, so it can't read or change anyone's real input-method files. Checked against the live input method, it gives the same first choice on 98% of 456 typed phrases; the rest come from that user's personal history.
2. **Rows.** The 96 rows were written into a scratch copy of the learned-word database, which the engine then loaded.
3. **Warm-start.**
   - We built model folders from the training sentences with Apple's own model library, in empty scratch folders. The format is the one the input method itself uses.
   - The engine loaded each folder in place of an empty adaptive model.
4. **Benchmark.** Each test sentence's Zhuyin was fed to the engine in each configuration, and the first output was compared with the original.

**What has and hasn't been done live**

| | Offline (harness) | Live Mac |
|---|---|---|
| **Rows** | the 96-row pack and the draft list, measured on about 39,000 test sentences | earlier experiments added a few test rows to one Mac's real database, with backups. They took effect when typing and survived the input method's saves and a reboot. The 96-row pack itself has not been installed live |
| **Warm-start** | 10 training-text choices measured | **never installed on any Mac** |

**Why the warm-start counts as untested.** Installing it live raises questions the offline runs can't answer:
- **Access:** the real model sits in the input method's protected container. Changing it needs Full Disk Access and a stopped input method.
- **Loading:** does the running input method pick up a changed model, or overwrite it with its in-memory copy at the next save?
- **Merging:** adding counts into a user's existing model, which keeps their own typing history, has never been tried. Replacing the model would erase that history.
- **Size:** every large model we built stopped growing at 2 MiB, and what is fed first counts most: news before literary and web text removed 9.5% of news errors, news after it only 1.8%. How a user's existing model would share that space is unknown.
- **Decay:** the model keeps decay counters. We don't know whether added counts fade or get trimmed over time.
- **Real typing:** we don't know how the input method splits a user's typing into words, so we can't predict how added counts interact with later typing.

**What a live test would involve:**
1. Back up the model folder and stop the input method.
2. Add counts from a small training set.
3. Restart the input method.
4. Type sentences the offline run says should change (為求酒放 → 為求久放), and check again after a save and a restart.
5. If anything looks wrong, restore the backup.
