# Benchmark report (v1.2)

Rules: benchmark/rules.txt + a private list of personal names from the source texts.
The news set's rare-word and context rules also see the news training text.

**System names**

| Name | What is added to stock Apple |
|---|---|
| base | nothing; a fresh user |
| rows | the published 96 一-rows (`starter/rows.tsv`) |
| rows2 | 91 rows mined from literary + web training text (draft, not published) |
| rows2+96 | the two packs above together |
| rowsN | 18 rows mined from news training text (draft, not published) |
| rowsN+2+96 | all 205 rows |
| dyn-X | adaptive model warm-started from text X. In `news+lit+c4`, the literary and web text was fed first and news last |
| combo-X | rows + dyn-X |
| combo2-X | rows2+96 + dyn-X |
| combo3-X | rowsN+2+96 + dyn-X |

| Set | System | n | strict | fair | fair errors | error reduction vs base | fixed / broken (fair) |
|---|---|---|---|---|---|---|---|
| lit_test | base | 16248 | 70.3% | 83.8% | 2625 | +0.0% | +0 / −0 |
| lit_test | combo2-lit+c4 | 16248 | 71.5% | 85.4% | 2365 | +9.9% | +393 / −133 |
| lit_test | combo-lit+c4 | 16248 | 71.4% | 85.3% | 2394 | +8.8% | +362 / −131 |
| lit_test | combo-lit | 16248 | 71.2% | 85.2% | 2410 | +8.2% | +406 / −191 |
| lit_test | rows2+96 | 16248 | 71.2% | 85.0% | 2443 | +6.9% | +187 / −5 |
| lit_test | rowsN+2+96 | 16248 | 71.2% | 85.0% | 2444 | +6.9% | +187 / −6 |
| lit_test | rows | 16248 | 71.1% | 84.8% | 2472 | +5.8% | +155 / −2 |
| lit_test | combo3-news | 16248 | 70.7% | 84.7% | 2480 | +5.5% | +320 / −175 |
| lit_test | dyn-lit+c4 | 16248 | 70.7% | 84.5% | 2515 | +4.2% | +242 / −132 |
| lit_test | combo-errw-uni-min2 | 16248 | 70.3% | 84.5% | 2521 | +4.0% | +194 / −90 |
| lit_test | dyn-lit | 16248 | 70.6% | 84.5% | 2524 | +3.8% | +291 / −190 |
| lit_test | dyn-lit-targeted | 16248 | 69.8% | 84.2% | 2560 | +2.5% | +295 / −230 |
| lit_test | dyn-c4-all | 16248 | 70.3% | 84.2% | 2569 | +2.1% | +191 / −135 |
| lit_test | combo-errw-uni | 16248 | 70.0% | 84.2% | 2569 | +2.1% | +230 / −174 |
| lit_test | combo-errw-ctx | 16248 | 69.9% | 84.2% | 2569 | +2.1% | +229 / −173 |
| lit_test | rows2 | 16248 | 70.4% | 84.1% | 2587 | +1.4% | +41 / −3 |
| lit_test | dyn-c4-20k | 16248 | 70.0% | 83.8% | 2638 | -0.5% | +186 / −199 |
| lit_test | dyn-news | 16248 | 69.9% | 83.7% | 2642 | -0.6% | +154 / −171 |
| lit_test | dyn-errw-uni-min2 | 16248 | 69.5% | 83.6% | 2670 | -1.7% | +40 / −85 |
| lit_test | dyn-errw-ctx | 16248 | 69.1% | 83.3% | 2714 | -3.4% | +78 / −167 |
| lit_test | dyn-errw-uni | 16248 | 69.2% | 83.3% | 2715 | -3.4% | +80 / −170 |
| c4_test | base | 5020 | 68.1% | 80.5% | 981 | +0.0% | +0 / −0 |
| c4_test | combo2-lit+c4 | 5020 | 69.9% | 82.2% | 896 | +8.7% | +123 / −38 |
| c4_test | combo-lit+c4 | 5020 | 69.4% | 81.8% | 912 | +7.0% | +107 / −38 |
| c4_test | dyn-c4-all | 5020 | 69.3% | 81.5% | 928 | +5.4% | +93 / −40 |
| c4_test | dyn-lit+c4 | 5020 | 69.0% | 81.4% | 935 | +4.7% | +84 / −38 |
| c4_test | rowsN+2+96 | 5020 | 69.0% | 81.3% | 938 | +4.4% | +43 / −0 |
| c4_test | rows2+96 | 5020 | 69.0% | 81.3% | 938 | +4.4% | +43 / −0 |
| c4_test | dyn-c4-20k | 5020 | 69.1% | 81.2% | 945 | +3.7% | +94 / −58 |
| c4_test | combo3-news | 5020 | 69.3% | 81.1% | 948 | +3.4% | +100 / −67 |
| c4_test | combo-lit | 5020 | 69.0% | 81.1% | 949 | +3.3% | +84 / −52 |
| c4_test | rows | 5020 | 68.6% | 81.0% | 954 | +2.8% | +27 / −0 |
| c4_test | rows2 | 5020 | 68.6% | 80.9% | 961 | +2.0% | +20 / −0 |
| c4_test | dyn-lit | 5020 | 68.6% | 80.7% | 970 | +1.1% | +63 / −52 |
| c4_test | combo-errw-uni-min2 | 5020 | 67.6% | 80.6% | 976 | +0.5% | +28 / −23 |
| c4_test | dyn-news | 5020 | 68.4% | 80.3% | 987 | -0.6% | +61 / −67 |
| c4_test | combo-errw-ctx | 5020 | 67.3% | 80.2% | 992 | -1.1% | +36 / −47 |
| c4_test | combo-errw-uni | 5020 | 67.4% | 80.2% | 993 | -1.2% | +36 / −48 |
| c4_test | dyn-errw-uni-min2 | 5020 | 67.1% | 80.0% | 1002 | -2.1% | +2 / −23 |
| c4_test | dyn-lit-targeted | 5020 | 68.0% | 80.0% | 1003 | -2.2% | +57 / −79 |
| c4_test | dyn-errw-ctx | 5020 | 66.8% | 79.7% | 1018 | -3.8% | +10 / −47 |
| c4_test | dyn-errw-uni | 5020 | 66.9% | 79.7% | 1020 | -4.0% | +9 / −48 |
| news_test | base | 18200 | 75.7% | 85.0% | 2730 | +0.0% | +0 / −0 |
| news_test | combo3-news | 18200 | 78.6% | 87.5% | 2277 | +16.6% | +618 / −165 |
| news_test | dyn-news | 18200 | 77.8% | 86.7% | 2424 | +11.2% | +476 / −170 |
| news_test | combo3-news+lit+c4 | 18200 | 76.7% | 86.0% | 2542 | +6.9% | +360 / −172 |
| news_test | combo2-lit+c4 | 18200 | 76.6% | 85.9% | 2559 | +6.3% | +341 / −170 |
| news_test | rowsN+2+96 | 18200 | 76.4% | 85.8% | 2586 | +5.3% | +148 / −4 |
| news_test | rows2+96 | 18200 | 76.4% | 85.7% | 2600 | +4.8% | +133 / −3 |
| news_test | combo-lit+c4 | 18200 | 76.3% | 85.6% | 2615 | +4.2% | +286 / −171 |
| news_test | rows | 18200 | 76.1% | 85.4% | 2655 | +2.7% | +77 / −2 |
| news_test | combo-lit | 18200 | 75.9% | 85.4% | 2660 | +2.6% | +259 / −189 |
| news_test | dyn-c4-all | 18200 | 76.1% | 85.4% | 2665 | +2.4% | +236 / −171 |
| news_test | rows2 | 18200 | 76.0% | 85.3% | 2670 | +2.2% | +61 / −1 |
| news_test | dyn-news+lit+c4 | 18200 | 76.0% | 85.3% | 2680 | +1.8% | +221 / −171 |
| news_test | dyn-c4-20k | 18200 | 75.9% | 85.3% | 2680 | +1.8% | +234 / −184 |
| news_test | dyn-lit+c4 | 18200 | 76.0% | 85.3% | 2682 | +1.8% | +218 / −170 |
| news_test | combo-errw-uni-min2 | 18200 | 74.7% | 85.2% | 2699 | +1.1% | +98 / −67 |
| news_test | rowsN | 18200 | 75.8% | 85.1% | 2716 | +0.5% | +15 / −1 |
| news_test | dyn-lit | 18200 | 75.6% | 85.0% | 2724 | +0.2% | +193 / −187 |
| news_test | combo-errw-uni | 18200 | 74.8% | 85.0% | 2737 | -0.3% | +132 / −139 |
| news_test | combo-errw-ctx | 18200 | 74.4% | 85.0% | 2738 | -0.3% | +132 / −140 |
| news_test | dyn-errw-uni-min2 | 18200 | 74.3% | 84.8% | 2771 | -1.5% | +21 / −62 |
| news_test | dyn-lit-targeted | 18200 | 75.3% | 84.7% | 2781 | -1.9% | +178 / −229 |
| news_test | dyn-errw-uni | 18200 | 74.4% | 84.5% | 2812 | -3.0% | +54 / −136 |
| news_test | dyn-errw-ctx | 18200 | 74.0% | 84.5% | 2813 | -3.0% | +53 / −136 |
| user | base | 449 | 94.9% | 97.6% | 11 | +0.0% | +0 / −0 |
| user | combo-errw-uni | 449 | 95.3% | 98.2% | 8 | +27.3% | +3 / −0 |
| user | combo-errw-ctx | 449 | 95.3% | 98.2% | 8 | +27.3% | +3 / −0 |
| user | combo-lit | 449 | 96.0% | 98.2% | 8 | +27.3% | +3 / −0 |
| user | rowsN+2+96 | 449 | 95.3% | 98.0% | 9 | +18.2% | +2 / −0 |
| user | combo-errw-uni-min2 | 449 | 95.5% | 98.0% | 9 | +18.2% | +2 / −0 |
| user | dyn-lit | 449 | 95.8% | 98.0% | 9 | +18.2% | +2 / −0 |
| user | combo3-news | 449 | 96.0% | 98.0% | 9 | +18.2% | +3 / −1 |
| user | combo-lit+c4 | 449 | 95.5% | 98.0% | 9 | +18.2% | +3 / −1 |
| user | combo2-lit+c4 | 449 | 95.5% | 98.0% | 9 | +18.2% | +3 / −1 |
| user | rows2+96 | 449 | 95.3% | 98.0% | 9 | +18.2% | +2 / −0 |
| user | rows | 449 | 95.3% | 98.0% | 9 | +18.2% | +2 / −0 |
| user | dyn-errw-uni | 449 | 94.9% | 97.8% | 10 | +9.1% | +1 / −0 |
| user | dyn-errw-ctx | 449 | 94.9% | 97.8% | 10 | +9.1% | +1 / −0 |
| user | dyn-lit+c4 | 449 | 95.1% | 97.6% | 11 | +0.0% | +1 / −1 |
| user | dyn-c4-all | 449 | 95.1% | 97.6% | 11 | +0.0% | +1 / −1 |
| user | dyn-errw-uni-min2 | 449 | 95.1% | 97.6% | 11 | +0.0% | +0 / −0 |
| user | dyn-lit-targeted | 449 | 94.9% | 97.6% | 11 | +0.0% | +2 / −2 |
| user | dyn-news | 449 | 95.5% | 97.6% | 11 | +0.0% | +1 / −1 |
| user | rows2 | 449 | 94.9% | 97.6% | 11 | +0.0% | +0 / −0 |
| user | dyn-c4-20k | 449 | 94.9% | 97.3% | 12 | -9.1% | +1 / −2 |

## Base error spans by class

- **lit_test**: real 2517, same 1262, context 605, yi 403, honest 296, rare 216, reading 152, name 129, drop 6
- **c4_test**: real 1072, same 298, context 241, rare 155, yi 135, honest 114, reading 37, name 34, drop 23
- **news_test**: real 2791, same 694, context 584, honest 451, yi 278, rare 164, reading 128, name 3
- **user**: real 9, honest 6, context 3, yi 2, same 2, rare 1
