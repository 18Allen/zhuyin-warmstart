# Benchmark report

Rules: benchmark/rules.txt + a private list of personal names from the source texts

| Set | System | n | strict | fair | fair errors | error reduction vs base | fixed / broken (fair) |
|---|---|---|---|---|---|---|---|
| lit_test | base | 16248 | 70.3% | 83.8% | 2625 | +0.0% | +0 / −0 |
| lit_test | combo-lit+c4 | 16248 | 71.4% | 85.3% | 2394 | +8.8% | +362 / −131 |
| lit_test | combo-lit | 16248 | 71.2% | 85.2% | 2410 | +8.2% | +406 / −191 |
| lit_test | rows | 16248 | 71.1% | 84.8% | 2472 | +5.8% | +155 / −2 |
| lit_test | dyn-lit+c4 | 16248 | 70.7% | 84.5% | 2515 | +4.2% | +242 / −132 |
| lit_test | combo-errw-uni-min2 | 16248 | 70.3% | 84.5% | 2521 | +4.0% | +194 / −90 |
| lit_test | dyn-lit | 16248 | 70.6% | 84.5% | 2524 | +3.8% | +291 / −190 |
| lit_test | dyn-lit-targeted | 16248 | 69.8% | 84.2% | 2560 | +2.5% | +295 / −230 |
| lit_test | dyn-c4-all | 16248 | 70.3% | 84.2% | 2569 | +2.1% | +191 / −135 |
| lit_test | combo-errw-uni | 16248 | 70.0% | 84.2% | 2569 | +2.1% | +230 / −174 |
| lit_test | combo-errw-ctx | 16248 | 69.9% | 84.2% | 2569 | +2.1% | +229 / −173 |
| lit_test | dyn-c4-20k | 16248 | 70.0% | 83.8% | 2638 | -0.5% | +186 / −199 |
| lit_test | dyn-errw-uni-min2 | 16248 | 69.5% | 83.6% | 2670 | -1.7% | +40 / −85 |
| lit_test | dyn-errw-ctx | 16248 | 69.1% | 83.3% | 2714 | -3.4% | +78 / −167 |
| lit_test | dyn-errw-uni | 16248 | 69.2% | 83.3% | 2715 | -3.4% | +80 / −170 |
| c4_test | base | 5020 | 68.1% | 80.5% | 981 | +0.0% | +0 / −0 |
| c4_test | combo-lit+c4 | 5020 | 69.4% | 81.8% | 912 | +7.0% | +107 / −38 |
| c4_test | dyn-c4-all | 5020 | 69.3% | 81.5% | 928 | +5.4% | +93 / −40 |
| c4_test | dyn-lit+c4 | 5020 | 69.0% | 81.4% | 935 | +4.7% | +84 / −38 |
| c4_test | dyn-c4-20k | 5020 | 69.1% | 81.2% | 945 | +3.7% | +94 / −58 |
| c4_test | combo-lit | 5020 | 69.0% | 81.1% | 949 | +3.3% | +84 / −52 |
| c4_test | rows | 5020 | 68.6% | 81.0% | 954 | +2.8% | +27 / −0 |
| c4_test | dyn-lit | 5020 | 68.6% | 80.7% | 970 | +1.1% | +63 / −52 |
| c4_test | combo-errw-uni-min2 | 5020 | 67.6% | 80.6% | 976 | +0.5% | +28 / −23 |
| c4_test | combo-errw-ctx | 5020 | 67.3% | 80.2% | 992 | -1.1% | +36 / −47 |
| c4_test | combo-errw-uni | 5020 | 67.4% | 80.2% | 993 | -1.2% | +36 / −48 |
| c4_test | dyn-errw-uni-min2 | 5020 | 67.1% | 80.0% | 1002 | -2.1% | +2 / −23 |
| c4_test | dyn-lit-targeted | 5020 | 68.0% | 80.0% | 1003 | -2.2% | +57 / −79 |
| c4_test | dyn-errw-ctx | 5020 | 66.8% | 79.7% | 1018 | -3.8% | +10 / −47 |
| c4_test | dyn-errw-uni | 5020 | 66.9% | 79.7% | 1020 | -4.0% | +9 / −48 |
| user | base | 449 | 94.9% | 97.6% | 11 | +0.0% | +0 / −0 |
| user | combo-errw-uni | 449 | 95.3% | 98.2% | 8 | +27.3% | +3 / −0 |
| user | combo-errw-ctx | 449 | 95.3% | 98.2% | 8 | +27.3% | +3 / −0 |
| user | combo-lit | 449 | 96.0% | 98.2% | 8 | +27.3% | +3 / −0 |
| user | combo-errw-uni-min2 | 449 | 95.5% | 98.0% | 9 | +18.2% | +2 / −0 |
| user | dyn-lit | 449 | 95.8% | 98.0% | 9 | +18.2% | +2 / −0 |
| user | combo-lit+c4 | 449 | 95.5% | 98.0% | 9 | +18.2% | +3 / −1 |
| user | rows | 449 | 95.3% | 98.0% | 9 | +18.2% | +2 / −0 |
| user | dyn-errw-uni | 449 | 94.9% | 97.8% | 10 | +9.1% | +1 / −0 |
| user | dyn-errw-ctx | 449 | 94.9% | 97.8% | 10 | +9.1% | +1 / −0 |
| user | dyn-lit+c4 | 449 | 95.1% | 97.6% | 11 | +0.0% | +1 / −1 |
| user | dyn-c4-all | 449 | 95.1% | 97.6% | 11 | +0.0% | +1 / −1 |
| user | dyn-errw-uni-min2 | 449 | 95.1% | 97.6% | 11 | +0.0% | +0 / −0 |
| user | dyn-lit-targeted | 449 | 94.9% | 97.6% | 11 | +0.0% | +2 / −2 |
| user | dyn-c4-20k | 449 | 94.9% | 97.3% | 12 | -9.1% | +1 / −2 |

## Base error spans by class

- **lit_test**: real 2517, same 1262, context 605, yi 403, honest 296, rare 216, reading 152, name 129, drop 6
- **c4_test**: real 1072, same 298, context 241, rare 155, yi 135, honest 114, reading 37, name 34, drop 23
- **user**: real 9, honest 6, context 3, yi 2, same 2, rare 1
