# zhuyin-warmstart: a localized default vocabulary for Apple's Zhuyin input

A *warm start* gives a learning system a better starting point than a blank slate. Here, Apple's Zhuyin input starts from Taiwanese-localized defaults and keeps learning from each user as usual.

**Status: research in progress (started Nov. 2026). This repository currently holds the project description; code and data will be added as they are cleaned up for release.**

## The problem

Apple's built-in Traditional Chinese Zhuyin input method (注音) picks a default word for every reading you type. When the default is wrong, you have to stop and pick another candidate, and words you already typed can change while you keep typing. For Taiwanese users, some defaults follow Mainland usage or miss local terms and names.

The input method learns from what each user types, but every user starts from the same defaults. **This project asks whether a small, localized starter vocabulary (about 2,000 words) can give Taiwanese users better defaults from day one**, while leaving the input method free to adapt to each person afterwards.

## Approach

1. **Understand the system.** Controlled, reversible experiments on the input method's on-device learning store, to learn which rules decide the default: how learned words, typing history and recency interact.
2. **Measure where it is wrong.** Automated, non-committing scans of what the input method outputs for real Taiwanese text, with metrics:
   - first-candidate (top-1) accuracy;
   - character error rate;
   - **flip rate**: how often already-typed characters change while typing continues.
3. **Rank fixes.** Score each candidate word by expected corrections saved (how often it is used × how likely the input method gets it wrong × characters at stake), minus the cost of displacing words with the same reading. Then select under a fixed budget.
4. **Apply gently.** Add only words the input method measurably gets wrong. Skip any reading where the user has already made their own choice. Every change is reversible, and the user's typing always has the last word.

## Findings so far

- A single learned entry overrides the built-in default for its reading, but loses to the user's own typing history. That makes a starter list behave like a "first guess" the user can overrule with one choice.
- **Guessing where errors are is not enough.** A first ranking built from corpus frequency assumed that words missing from an open-source dictionary would also be missing from Apple's. On the top 157 candidates, Apple's default was right for all but 3 genuine errors (about 2%). The project therefore moves from *predicting* errors to *measuring* them, by scanning sentences in context.
- Corpus quality matters: an early ranking was dominated by advertising text and needed per-document caps and source weighting.

## Data sources

Corpora and word lists are open-licensed or public:
- Taiwanese web text (C4-derived) and Wikipedia, filtered by a Taiwan-origin classifier and a spam filter;
- the NTU PTT corpus API;
- libchewing (readings);
- OpenCC (Taiwan phrase conversions);
- the [caris-events/invade](https://github.com/caris-events/invade) list of Mainland-usage terms.

Licences will be listed per file when data are released.

## Privacy

Every analysis of a personal lexicon runs locally and read-only. Only aggregate counts are reported. No personal dictionary or typing history will be published.

## Roadmap

- [ ] In-context error scan on corpus sentences (top-1 accuracy, character error rate, flip rate).
- [ ] Test multi-word phrase entries and Text Replacements (for names).
- [ ] Measurement-driven ranking and a public candidate list.
- [ ] Insert planner that respects each user's existing choices, with a cleanup step for accidental entries.
- [ ] Benchmark on a clean test account, before and after.

## Disclaimer

This is an independent research project, not affiliated with Apple. Modifying input-method data is unsupported by Apple; any tool released here will default to read-only analysis and keep backups.
