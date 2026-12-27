# Benchmark design

**Version 1.2 · 2026-12-27.** Changes are logged at the end.

**Question:** when a Taiwanese user types Zhuyin for a sentence, how often does the input method's automatic output equal what they meant?

**What the benchmark does:**
1. Take real Taiwanese writing.
2. Generate the keys a person would type, using the Ministry of Education's dictionaries.
3. Feed those keys to an input method.
4. Compare its first output with the original.

**Errors that don't count:** writer's choices (他/她), names, rare words and homophones that need wider context. These are separated out by explicit rules that can be edited, so the error rate reflects mistakes a better input method could avoid. The strict exact-match score is always reported alongside.

## 1. Data

| Set | Source | Role | Sentences |
|---|---|---|---|
| lit_test | New Taipei City literary-award collections (public PDFs) | test | 16,248 |
| c4_test | zh-TW C4 web text, file part 1 | test | 5,020 |
| news_test | PTS news (公視新聞網), 399 articles, 2021–2026 | test | 18,200 |
| user | one user's 449 typed phrases, with the readings they actually typed | test | 449 |
| lit_train | Kaohsiung City literary-award collections | training text | 28,898 |
| c4_train | zh-TW C4, file part 0 | training text | 300,004 |
| news_train | PTS news, the other 801 articles | training text | 37,035 |

**Sentence rules:**
- Sentences are runs of Han characters between punctuation, 4–20 characters long.
- **Filtered out:**
  - Taiwanese written phonetically;
  - web spam;
  - Cantonese and simplified Chinese;
  - documents under 200 Han characters.
- **Train and test never share a document:** literature is split by city, web text by file, news by article.
- **News** is a random sample of articles, at most 160 per section. A sentence that appears twice is kept once. Its train and test articles come from one outlet and the same years, so news gains from news training text are a best case.

The source texts are copyrighted or third-party, so this repository publishes only aggregate results and short error words. The pipeline can rebuild the sets from the sources (§6).

## 2. Readings: what a person types

The input is the Zhuyin a Taiwanese user would type, not whatever a converter happens to produce. Our first version used an open-source converter, and about 1 in 5 of the errors it showed turned out to be **our** wrong input (兒子 typed ㄗˇ instead of ㄗ˙, 還 as ㄏㄨㄢˊ instead of ㄏㄞˊ).

Readings are now checked against the Ministry of Education's dictionaries:
- 《國語辭典簡編本》, which reflects modern usage;
- 《重編國語辭典修訂本》.

These dictionaries are used for lookup only and are not redistributed.

| Rule | Example |
|---|---|
| Split words with libchewing's modern vocabulary, never with archaic dictionary entries | 許多/地方/會, not 許多/地/方會 |
| A word keeps libchewing's reading if the MOE lists it; otherwise it takes the MOE reading, with libchewing's as a backup | 帶勁 ㄐㄧㄥˋ (backup ㄐㄧㄣˋ); 兒子 ㄦˊ ㄗ˙ (backup ㄗˇ) |
| A single character takes its most frequent standalone reading among the MOE readings plus common Taiwan readings. Apple's own ranking is never used | 與 ㄩˇ, 更 ㄍㄥˋ, 台 ㄊㄞˊ, 聘 ㄆㄧㄣˋ |
| Three fixed overrides where the frequency data are off | 還 ㄏㄞˊ, 什 ㄕㄣˊ, 陸 ㄌㄨˋ |
| 一 is always typed ㄧ (the user's habit) and 不 ㄅㄨˋ, with ㄅㄨˊ as a backup | 一樣 ㄧ ㄧㄤˋ |
| Particles alone keep their neutral tone | 的 ㄉㄜ˙ |

Each word also gets **backup readings**, which are tried only when the system is wrong (§4):
- **`alt`, a common way to type the same word:**
  - an MOE variant (又音, 語音, 讀音, 或讀);
  - libchewing's reading when it differs from the MOE (often the everyday Taiwan reading: 亞洲 ㄧㄚˇ, 血 ㄒㄧㄝˇ);
  - a neutral tone typed in full tone (曉得 ㄉㄜˊ, 爸爸 ㄅㄚˋ ㄅㄚˋ);
  - 不 as ㄅㄨˊ.

  A system that gets the sentence right this way counts as **right**.
- **`amb`, a genuinely different word:** another dictionary entry for the same characters, or another reading of a single character (說 ㄕㄨㄟˋ). If only this works, the input itself is ambiguous, and the sentence is **left out**.

**How the rules were found.** Two earlier versions were wrong in instructive ways:
- **v0 was too kind to Apple.** It chose single-character readings by Apple's own ranking.
- **v1 was too strict.** It used the MOE alone, which picked archaic readings and splits: 與 ㄩˋ, 台 ㄧˊ, 的是 ㄉㄧˊ ㄕˋ.

The v1 errors were found by listing every sentence whose result changed between versions and tracing the reading that caused it.

## 3. Systems

A system is anything that maps a Zhuyin string to its first output sentence.

**Apple's Zhuyin input method (macOS 27.2.1):**
- It is measured through a local, sandboxed harness on scratch data. That harness calls the same conversion engine the input method uses and reproduces the live input method's first output on 98% of 456 checks.
- The harness is not published, because it relies on undocumented system interfaces.

**The starter methods compared on top of Apple:**

| Config | What is added |
|---|---|
| base | nothing; a fresh user |
| rows | 96 learned-word entries for 一-words, picked by testing each entry |
| rows2, rowsN | 91 and 18 entries mined from training-text errors (literary + web, and news); draft |
| dyn-X | the input method's adaptive language model, pre-trained on text X |
| combo-X | rows + dyn-X (combo2 adds rows2; combo3 adds rows2 and rowsN) |

**How rows are mined.** Only training text is used: 80% for mining, 20% held out as a dev split.
1. Run stock Apple on the mining split and keep errors that no backup reading resolves. Drop interchangeable forms, names, listed rare words, typos and simplified spellings.
2. Widen each error to whole words, 2–6 characters, all in a dictionary.
3. Look the reading up in a clean engine to see the kind of error: word missing, wrong default, tone shortcut, or a phrase where context decides.
4. Load each row alone and run the dev sentences that contain its reading. Keep it only if it fixes at least one and breaks none. For news, wrong-default and tone rows need two fixes.
5. Load all kept rows together and check the dev split again.
6. **Review by hand.** Steps 1–5 still let through scraps, source typos and our own wrong readings, about a third of the 109 new rows.

Most candidates fail for lack of evidence: 5,182 of 6,273 (literary + web) and 1,430 of 1,619 (news) never occur in the dev split.

**Planned additional systems:** libchewing and McBopomofo.

## 4. Backup-reading pass

When a system gets a sentence wrong, each backup reading is tried:
- one word at a time;
- plus once with every touched word's first backup applied together.

Only words on or next to a wrong character are changed, with at most 24 attempts per sentence.
- **Right under an `alt` reading:** the sentence counts as right.
- **Right only under an `amb` reading:** the sentence is left out.

## 5. Scoring

**Strict:** the output equals the original exactly.

**Fair:** every error span (a run of wrong characters, widened to whole words) gets one class, checked in this order. Only `yi` and `real` count as errors.

| Class | Rule | Example (original vs output) | Error? |
|---|---|---|---|
| same | Interchangeable: pronouns, variant characters, accepted spellings (`[same]` list) | 她/他, 臺/台, 紀錄/記錄 | no, counted correct |
| reading | Right only under an ambiguous reading (§4) | — | left out |
| drop | Typo in the source, non-standard form, not Taiwan Mandarin (`[drop]`) | 以致於 | left out |
| name | Personal or place name (`[name]`, kept private) | — | left out |
| rare | Listed rare word, or automatic: the output is common words, while the original is uncommon and rare in the training text | 四破魚/四迫於, 襄理/鄉里 | left out |
| yi | Error on or next to 一 | 一般/一班, 不一樣/不壹樣 | **yes** |
| real (pinned) | Listed as a real error (`[real]`) | 三位/三味, 徬徨/彷徨 | **yes** |
| honest | Both sides are common dictionary words, so only wider context decides | 發聲/發生, 執業/職業 | left out |
| context | Single-character swap of two common characters that a character-bigram model of the training text can't decide either (needs a 10× preference) | 家以/家已, 各條/個條 | left out |
| real | Everything else, including swaps that neighbouring characters decide | 組決審/阻絕沈, 年生/年聲, 中部內/中不內 | **yes** |

**Reported for each system and test set:**
- strict %;
- fair %;
- fair errors;
- **error reduction against base** (relative);
- sentences **fixed / broken** against base;
- the class breakdown.

**Guarding the rules:**
- Rules live in [`benchmark/rules.txt`](../benchmark/rules.txt), with thresholds under `[settings]`.
- They are frozen before a new method is tested, and every system is scored with the same version.
- The judgment lists started from Claude's suggestions and were reviewed by a native Taiwanese user.

## 6. Running it

```
python3 benchmark/score.py --run RUN_DIR --rules benchmark/rules.txt \
    --lexicon path/to/libchewing/data/chewing [--rules private-names.txt] [--review review.tsv]
```

| File | Contents |
|---|---|
| `RUN_DIR/tests.json` | `{set: [{"text", "reading"}]}` |
| `RUN_DIR/outputs/<system>.json` | `{set: [first output per sentence]}`; `base` is the reference system |
| `RUN_DIR/alts/<system>.json` | backup-pass results, `{set: {"index": "alt"/"amb"}}` (optional) |
| `RUN_DIR/train.txt` | training text, one sentence per line (rare and context rules) |

The script writes `REPORT.md` and `errors-<set>.tsv`, the most frequent error pairs with their class.

## 7. Known limits

1. **No person has hand-checked the readings yet.** A hand check of about 200 random sentences is next.
2. **Sentences are capped at 20 characters**, which drops about 3% of literary text. A long-sentence set is planned.
3. **Three domains plus one user.** Chat text is missing, news is one outlet, and the user set is small: 11 fair errors at base.
4. **The judgment thresholds are choices,** documented and adjustable. That's why the strict score is always shown.
5. **Users adapt to their input method,** e.g. by typing character by character. The benchmark measures natural typing.

## Change log

| Date | Change |
|---|---|
| 2026-12-17 | Literary-award corpus; first converter (libchewing) |
| 2026-12-18 | 15 starter configurations; strict scoring |
| 2026-12-18 | Fair scoring with same/honest lists; user review of their phrases |
| 2026-12-18 | Name, rare, context and drop classes; Cantonese and simplified filter; review of the 180 most frequent error pairs |
| 2026-12-18 | v1: MOE dictionary readings with backup-reading pass (replaces converter readings) |
| 2026-12-18 | **v1.1: libchewing word split, MOE-checked readings, standalone-frequency single characters, common Taiwan readings as backups, all-backups-at-once try** (fixes v1's archaic readings) |
| 2026-12-27 | **v1.2: news test set; mined draft rows; news warm-start.** Literary and web scores are unchanged. Warm-start size and order measured ([starter guide](../starter/README.md)) |
