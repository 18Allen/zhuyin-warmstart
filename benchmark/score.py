#!/usr/bin/env python3
"""Score Zhuyin input-method outputs against original Taiwanese text: strict and "fair" scores.

Engine-agnostic: give it the test sentences, each system's first output per sentence, and (optionally)
the result of the backup-reading pass. Standard library only.

Inputs (see docs/benchmark.md for formats)
  --run DIR       DIR/tests.json            {set: [{"text": ..., "reading": ...}, ...]}
                  DIR/outputs/<system>.json {set: [output string per sentence]}  (system "base" = reference)
                  DIR/alts/<system>.json    optional {set: {"<index>": "alt" | "amb"}}
                  DIR/train.txt             training text, one sentence per line (rare/context rules only)
  --rules FILE    rules file (repeatable); later files add to earlier ones
  --lexicon DIR   libchewing data dir containing tsi.csv and word.csv (word frequencies, segmentation)
  --review FILE   optional per-sentence review for one set: "set<TAB>index<TAB>drop|honest|ok"
  --out DIR       where to write REPORT.md, results.csv and errors-<set>.tsv (default: --run DIR)

Every error span (run of wrong characters, widened to whole words) gets ONE class, checked in order:
  same > reading > drop > name > rare > yi > real(pinned) > honest > rare(auto) > context > real
Only yi and real count as errors in the fair score. See docs/benchmark.md §6.
"""
import argparse, collections, glob, json, math, os, re

SECTIONS = ('same', 'honest', 'real', 'name', 'rare', 'not_taiwan', 'drop')
LEFT_OUT = {'same', 'reading', 'name', 'rare', 'honest', 'context', 'drop'}
HAN = re.compile(r'^[\u3400-\u9fff\uf900-\ufaff]+$')


def load_rules(paths):
    g, st, sec = {k: [] for k in SECTIONS}, {}, None
    for path in paths:
        for line in open(path, encoding='utf-8'):
            line = line.split('#', 1)[0].strip()
            if not line:
                continue
            if line.startswith('['):
                sec = line.strip('[]'); continue
            if sec == 'settings':
                k, v = [x.strip() for x in line.split('=', 1)]; st[k] = float(v)
            elif sec in g:
                g[sec].append(set(line.split()))
    return g, st


def load_lexicon(d):
    """word -> highest libchewing frequency (Han words whose syllable count matches)"""
    freq = {}
    for fn in ('tsi.csv', 'word.csv'):
        for line in open(os.path.join(d, fn), encoding='utf-8'):
            if line.startswith('#'):
                continue
            p = line.rstrip('\n').split(',')
            if len(p) < 3 or not HAN.match(p[0]) or len(p[2].split(' ')) != len(p[0]):
                continue
            f = int(p[1]) if p[1].isdigit() else 0
            freq[p[0]] = max(f, freq.get(p[0], 0))
    return freq


class Scorer:
    def __init__(self, rules, lexicon, train_lines):
        self.G, st = rules
        self.F = lexicon
        self.CF = st.get('common_freq', 100)
        self.YI = st.get('yi_always_real', 1)
        self.RARE = st.get('rare_count', 3)
        self.CTX_RATIO = st.get('context_ratio', 10)
        self.CTX_CHAR = st.get('context_char_count', 1000)
        self.USE_CTX = st.get('use_context_rule', 1)
        self.SAME_CH = [g for g in self.G['same'] if all(len(x) == 1 for x in g)]
        self.NOT_TW = [m for g in self.G['not_taiwan'] for m in g]
        self.UNI, self.BI = collections.Counter(), collections.Counter()
        for t in train_lines:
            self.UNI.update(t); self.BI.update(t[i:i + 2] for i in range(len(t) - 1))
        self.cache, self.regions = {}, {}

    # --- helpers ---------------------------------------------------------------------------
    def in_group(self, sec, a, b):
        return any(a in g and b in g for g in self.G[sec])

    def in_word(self, sec, t, a, b):
        for g in self.G[sec]:
            if len(g) != 1:
                continue
            (w,) = g
            k = t.find(w)
            while k != -1:
                if k <= a and b <= k + len(w):
                    return True
                k = t.find(w, k + 1)
        return False

    def bounds(self, text, maxlen=8):
        """fewest words over the lexicon, ties broken by higher frequency"""
        n = len(text); best = [None] * (n + 1); best[0] = (0, 0.0, None)
        for i in range(n):
            if best[i] is None:
                continue
            for L in range(1, min(maxlen, n - i) + 1):
                w = text[i:i + L]
                if w not in self.F:
                    continue
                cand = (best[i][0] + 1, best[i][1] - math.log(self.F[w] + 1), i)
                if best[i + L] is None or cand[:2] < best[i + L][:2]:
                    best[i + L] = cand
        if best[n] is None:
            return None
        out, j = [], n
        while j > 0:
            i = best[j][2]; out.append((i, j)); j = i
        return out[::-1]

    def count(self, s):
        return self.UNI[s] if len(s) == 1 else min(self.BI[s[i:i + 2]] for i in range(len(s) - 1))

    def bigram_logp(self, text, a, b):
        return sum(math.log((self.BI[text[i:i + 2]] + 0.5) / (self.UNI[text[i]] + 0.5 * 5000))
                   for i in range(max(0, a - 1), min(len(text) - 1, b)))

    def common_words(self, text, bd, a, b):
        ws = [text[s:e] for s, e in bd if s < b and e > a]
        return bool(ws) and all(len(w) >= 2 and self.F.get(w, 0) >= self.CF for w in ws)

    @staticmethod
    def spans(o, t):
        s, i = [], 0
        while i < len(t):
            if o[i] != t[i]:
                j = i
                while j < len(t) and o[j] != t[j]:
                    j += 1
                s.append((i, j)); i = j
            else:
                i += 1
        return s

    @staticmethod
    def region(a, b, *bs):
        changed = True
        while changed:
            changed = False
            for bd in bs:
                for s, e in bd:
                    if s < b and e > a and (s < a or e > b):
                        a, b = min(a, s), max(b, e); changed = True
        return a, b

    # --- classification ----------------------------------------------------------------------
    def classify(self, o, t):
        key = (o, t)
        if key in self.cache:
            return self.cache[key]
        if len(o) != len(t):
            self.cache[key], self.regions[key] = ['real'], [(t, o)]
            return ['real']
        res, reg = [], []
        bt, bo = self.bounds(t), self.bounds(o)
        for a, b in self.spans(o, t):
            A, B = self.region(a, b, *(x for x in (bt, bo) if x))
            tw, ow = t[A:B], o[A:B]
            reg.append((tw, ow))
            res.append(self._one(o, t, a, b, A, B, tw, ow, bt, bo))
        self.cache[key], self.regions[key] = res, reg
        return res

    def _one(self, o, t, a, b, A, B, tw, ow, bt, bo):
        if all(any(o[j] in g and t[j] in g for g in self.SAME_CH) for j in range(a, b)):
            return 'same'
        if self.in_group('same', tw, ow):
            return 'same'
        if self.in_group('drop', tw, ow):
            return 'drop'
        if self.in_group('name', tw, ow) or self.in_word('name', t, a, b):
            return 'name'
        if self.in_group('rare', tw, ow) or self.in_word('rare', t, a, b):
            return 'rare'
        if self.YI and ('一' in t[max(0, a - 1):b + 1] or '一' in o[a:b] or '壹' in o[a:b]):
            return 'yi'
        if self.in_group('real', tw, ow):
            return 'real'
        if self.in_group('honest', tw, ow) or (bt and bo and self.common_words(t, bt, A, B)
                                               and self.common_words(o, bo, A, B)):
            return 'honest'
        if bt and bo and self.common_words(o, bo, A, B) and not self.common_words(t, bt, A, B) \
                and self.count(tw) < self.RARE:
            return 'rare'
        if self.USE_CTX and B - A == 1 and self.UNI[tw] >= self.CTX_CHAR and self.UNI[ow] >= self.CTX_CHAR \
                and self.bigram_logp(t, a, b) - self.bigram_logp(o, a, b) < math.log(self.CTX_RATIO):
            return 'context'
        return 'real'


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--run', required=True)
    ap.add_argument('--rules', action='append', required=True)
    ap.add_argument('--lexicon', required=True)
    ap.add_argument('--review')
    ap.add_argument('--out')
    a = ap.parse_args()
    out_dir = a.out or a.run
    T = json.load(open(os.path.join(a.run, 'tests.json'), encoding='utf-8'))
    R = {os.path.basename(f)[:-5]: json.load(open(f, encoding='utf-8'))
         for f in glob.glob(os.path.join(a.run, 'outputs', '*.json'))}
    ALTS = {os.path.basename(f)[:-5]: {s: {int(i): k for i, k in v.items()} for s, v in json.load(open(f)).items()}
            for f in glob.glob(os.path.join(a.run, 'alts', '*.json'))}
    train_path = os.path.join(a.run, 'train.txt')
    train = [l.strip() for l in open(train_path, encoding='utf-8')] if os.path.exists(train_path) else []
    sc = Scorer(load_rules(a.rules), load_lexicon(a.lexicon), train)
    review = collections.defaultdict(dict)
    if a.review:
        for line in open(a.review, encoding='utf-8'):
            p = line.rstrip('\n').split('\t')
            if len(p) == 3 and not line.startswith('#'):
                review[p[0]][int(p[1])] = p[2]

    def classes(system, ts, i, o, t):
        c = sc.classify(o, t)
        mark = review[ts].get(i)
        if mark == 'honest':
            return ['honest'] * len(c)
        k = ALTS.get(system, {}).get(ts, {}).get(i)
        if k == 'alt':
            return ['same'] * len(c)
        if k == 'amb':
            return [x if x == 'same' else 'reading' for x in c]
        return c

    lines = ['# Benchmark report', '', f'Rules: {", ".join(a.rules)}', '',
             '| Set | System | n | strict | fair | fair errors | error reduction vs base | fixed / broken (fair) |',
             '|---|---|---|---|---|---|---|---|']
    examples, csv = {}, ['set,system,n,strict,fair,fair_errors,error_reduction,fixed,broken']
    for ts in T:
        items = [(i, x) for i, x in enumerate(T[ts])
                 if review[ts].get(i) != 'drop' and not any(m in x['text'] for m in sc.NOT_TW)]
        status, base_cls = {}, collections.Counter()
        for system, r in R.items():
            if ts not in r:
                continue
            st = []
            for i, x in items:
                o, t = r[ts][i], x['text']
                if o == t or review[ts].get(i) == 'ok':
                    st.append('ok'); continue
                c = classes(system, ts, i, o, t)
                if system == 'base':
                    base_cls.update(c)
                st.append('fair' if all(k in LEFT_OUT for k in c) else 'wrong')
            status[system] = st
        if 'base' not in status:
            continue
        n, b = len(items), status['base']; be = sum(x == 'wrong' for x in b)
        for system in sorted(status, key=lambda s: (s != 'base', sum(x == 'wrong' for x in status[s]))):
            st = status[system]
            s1, e = sum(x == 'ok' for x in st), sum(x == 'wrong' for x in st)
            fx = sum(1 for x, y in zip(b, st) if x == 'wrong' and y != 'wrong')
            br = sum(1 for x, y in zip(b, st) if x != 'wrong' and y == 'wrong')
            red = 100 * (be - e) / be if be else 0.0
            lines.append(f'| {ts} | {system} | {n} | {100*s1/n:.1f}% | {100*(n-e)/n:.1f}% | {e} | {red:+.1f}% | +{fx} / −{br} |')
            csv.append(f'{ts},{system},{n},{s1/n:.4f},{(n-e)/n:.4f},{e},{red/100:.4f},{fx},{br}')
        examples[ts] = base_cls
        # error list for the reference system
        pairs = collections.defaultdict(lambda: [0, collections.Counter()])
        for i, x in items:
            o, t = R['base'][ts][i], x['text']
            if o == t:
                continue
            c = classes('base', ts, i, o, t)
            for k, (tw, ow) in zip(c, sc.regions[(o, t)]):
                pairs[(tw, ow)][0] += 1; pairs[(tw, ow)][1][k] += 1
        with open(os.path.join(out_dir, f'errors-{ts}.tsv'), 'w', encoding='utf-8') as f:
            f.write('count\tclass\toriginal\toutput\n')
            for (tw, ow), (cnt, kc) in sorted(pairs.items(), key=lambda kv: -kv[1][0]):
                f.write(f'{cnt}\t{kc.most_common(1)[0][0]}\t{tw}\t{ow}\n')
    lines += ['', '## Base error spans by class', '']
    lines += [f'- **{ts}**: ' + ', '.join(f'{k} {v}' for k, v in c.most_common()) for ts, c in examples.items()]
    open(os.path.join(out_dir, 'REPORT.md'), 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    open(os.path.join(out_dir, 'results.csv'), 'w', encoding='utf-8').write('\n'.join(csv) + '\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
