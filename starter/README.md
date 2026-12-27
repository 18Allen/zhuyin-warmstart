# Starter: applying the measured fixes to your own Mac

This folder has the materials and procedures for the starter methods measured in the benchmark. The three routes run from safest to riskiest.

| Route | What you do | Measured effect (benchmark v1.1) | Risk |
|---|---|---|---|
| **A. Type once** | Type 30 words from `rows.tsv` and pick them | about a tenth of route B: 14 of its 154 exact-match fixes | none: normal typing |
| **B. Add rows** | Add all 96 words to the input method's learned-word database | 5.8% fewer avoidable errors on literary text (155 fixed, 2 broken), 2.8% on web text (27 fixed, none broken) and 2.7% on news (77 fixed, 2 broken) | moderate: edits an undocumented file; back it up |
| **C. Warm-start** | Pre-train the input method's adaptive language model on text like what you write | with B: 8.8% fewer errors on literary text, but about 1 sentence broken for every 2.8 fixed | high: undocumented private interface; **never tested on a live input method** |

**These routes are unsupported by Apple.** They are documented so you can choose for yourself. The benchmark numbers come from scratch copies of the engine, not from a live Mac. Routes B and C need you to write your own tooling; this repository gives procedures, not code that touches Apple's files.

---

## `rows.tsv`

The table has 96 entries, in the order they should be added (oldest first):

| Column | Meaning |
|---|---|
| `word` | the word to learn |
| `reading` | the Zhuyin as typed. Tones are marked on every syllable, with ˉ for the first tone (typed with the space bar). 一 is typed ㄧ (first tone), as many people type it |
| `apple_default` | what a fresh Mac gives for that reading |
| `install` | `type` = route A works; `row` = needs route B |
| `test_sentences_fixed` | test sentences (exact match) this entry fixes |

**Why 一-words:** most people type 一 in its base tone, but Apple's dictionary often stores 一-words only under the tone-changed reading. For example, 一般 is listed under ㄧˋ ㄅㄢ, so typing ㄧ ㄅㄢ gives 一班. A learned entry adds the missing reading.

**How the 96 were chosen:** each entry was tested on its own against training text and kept only if it fixed sentences without breaking any (E24).

**Scope of this version:** these rows are a **typing-convenience** fix. They let the input method find the intended word when 一 is typed in its base tone, but they don't address errors Apple makes when the tones are typed correctly.

A draft of the next version adds 109 rows mined from training-text errors: missing words (勉強 → 免搶), wrong defaults (家具 → 加劇), other tone shortcuts (進一步 → 近一步) and phrases (不一樣 → 不壹樣). It is held back until a native speaker has reviewed it, because about a third of the new rows are scraps or teach a wrong form.

---

## Route A: type once (30 words)

1. Switch to Zhuyin input.
2. For each row with `install = type`, type the `reading` and pick the `word` from the candidates if it isn't already the default.
3. That's all: the input method learns a word when you pick it.

**Why only 30:** for the other 66, the word isn't a candidate under the reading you type (一般 doesn't appear for ㄧ ㄅㄢ), so there is nothing to pick. Typing it character by character teaches the single characters, not the word. Those need route B.

---

## Route B: add rows to the learned-word database (all 96)

**What it is:** Apple's Zhuyin input stores learned words in an SQLite database:

```
~/Library/Dictionaries/DynamicPhraseLexicon_zh_Hant_zhuyin.db
```

Each learned word is one row, holding the word, its reading and syllable layout, and a recency counter. The input method also keeps a "last counter value" in a second small table.

**Behaviour we observed, and that matters here:**
- **A learned row beats the built-in default for its exact reading,** both on its own and in weak contexts. A stronger phrase still wins.
- **Your own later choices still win.** Picking another candidate re-learns your choice.
- **The database holds at most 3,000 rows.** When a new row would exceed that, the input method keeps the newest 2,500 by recency and deletes the rest. Check your row count first. If you are near 3,000, adding 96 rows will push out some of your oldest learned words.

**Procedure (you write the tooling):**
1. **Stop the input method.**
   - Switch to another input source.
   - Quit the Traditional Chinese input-method process with a normal terminate signal, and wait until it is gone. It restarts on demand.
   - Make sure no `-journal` file sits next to the database.
2. **Back up the database file.** Keep the copy until you are sure you are happy.
3. **Add one row per entry in `rows.tsv`, oldest first.**
   - Copy the exact format of a row the input method itself wrote for a word of the same length: reading, syllables, word lengths and text encoding.
   - Change only the word, the reading and the recency counter.
   - Give the new rows counter values above the current last value, in file order, then update the last value.
   - Do it in one transaction.
4. **Check the database** with SQLite's integrity check.
5. **Switch back to Zhuyin** (the input method restarts) and type a few readings from `rows.tsv` to confirm they now give the word.

**To undo:** stop the input method as in step 1, then copy the backup back. Or delete just the added rows.

We used this procedure on one Mac, one experiment at a time, with snapshots before each edit. The rows survived the input method's own saves and a reboot.

---

## Route C: warm-start the adaptive language model (untested on a live Mac)

What we did offline, and what "untested on a live Mac" leaves open, is spelled out in the [README appendix](../README.md#appendix-what-tested-offline-and-live-mean).

**What it is:** besides learned rows, the input method keeps an adaptive **word-trigram model**: counts of each word given up to two previous words. It lives in the input method's sandbox container:

```
~/Library/Containers/com.apple.inputmethod.TCIM/Data/Library/LanguageModeling/zh_Hant-dynamic.lm/
```

The model is read and written through Apple's private `LanguageModeling` framework. That framework can:
- open such a model;
- look up a word's token in the model's vocabulary;
- increase a token's usage count given its previous tokens;
- write the model back to disk.

Rows add readings the dictionary lacks. The trigram model re-weights candidates that already exist, depending on context. That's why the two combine.

**How we built the measured warm-starts (offline, on scratch folders):**
1. **Training text:** sentences of 4–20 Han characters, split at punctuation, with Taiwanese written phonetically, spam, Cantonese and simplified Chinese filtered out. The first measured models used two sources:
   - **Literary:** the Kaohsiung City literary-award prize collections (打狗鳳邑文學獎 作品集, public PDFs), 28,898 sentences;
   - **Web:** zh-TW web text from C4, 300,004 sentences.

   We don't redistribute either. The award collections are copyrighted, and the C4 text should be fetched from its source.
2. **Counting:** in a new, empty model folder, each sentence was split greedily into the longest words found in the model's vocabulary, starting from the sentence-start token. Each token's usage count was then increased once, given up to two previous tokens, and the model was written to disk.
3. **Testing:** the folder was loaded into a scratch copy of the conversion engine and run on the benchmark.

**What we measured:**

| Training text | Literary test | Web test |
|---|---|---|
| Literary + web, with route B rows | 8.8% fewer errors (362 fixed, 131 broken) | 7.0% fewer errors (107 fixed, 38 broken) |
| Web only, without rows | 2.1% fewer (broke 135) | 5.4% fewer (broke 40) |
| News only, without rows | 0.6% worse (broke 171) | 0.6% worse (broke 67) |
| Boosting only known error words | 3.4% worse | 4.0% worse |

On a news test set (18,200 sentences), the news warm-start gave 11.2% fewer errors (476 fixed, 170 broken); the literary + web one gave 1.8% fewer.

**Choose the text to match your own writing.** This matters more than the amount: 37,000 news sentences did far more for news than 329,000 literary and web sentences. Every warm-start broke some sentences that stock Apple got right.

**The model has a size limit.** Every large model we built stopped growing at 2 MiB, which 37,000 news sentences already reach. So the order matters. Error reduction on the three test sets, without rows:

| Fed in this order | News | Literary | Web |
|---|---|---|---|
| 5,000 news sentences | 5.0% | −2.0% (worse) | 0.0% |
| 10,000 news sentences | 8.2% | −1.9% (worse) | 1.2% |
| 20,000 news sentences | 9.9% | −2.1% (worse) | 0.2% |
| 37,000 news sentences | 11.2–11.6% | about −1% (worse) | about −1% (worse) |
| News, then literary + web | 9.5% | 2.7% | 2.0% |
| Literary + web, then news | 1.8% | 4.0% | 4.6% |

**Feed the text closest to your own writing first, then general text.** That order kept most of the news gain, helped on all three test sets, and broke the fewest news sentences (124). About 10,000 matching sentences already give most of the gain.

**If you try it on your own Mac (we have not):**
- Stop the input method and back up the whole `zh_Hant-dynamic.lm` folder.
- Prefer **adding counts into your existing model** to replacing it. Replacing would discard your own typing history.
- It needs container access, e.g. Full Disk Access for your terminal while you do it.
- **Unknowns:**
  - how the input method tokenizes your own commits;
  - how and when it decays or prunes counts;
  - whether a running input method overwrites the folder on its next save.
- To undo, stop the input method and restore the folder.

---

## Reproducing the measurements

The benchmark design, data rules and scoring are in [../docs/benchmark.md](../docs/benchmark.md). The aggregate results are in [../results/](../results/).
