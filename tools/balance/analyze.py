"""시뮬레이션 결과 요약: 승률(윌슨 95% 구간)·판 길이 분포(P5/중앙값/P95/최악 1%)."""
import json, glob, sys, math, collections
def wilson(w, n, z=1.96):
    if n == 0: return (0, 0)
    p = w / n; d = 1 + z * z / n; c = p + z * z / (2 * n); m = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)); return ((c - m) / d, (c + m) / d)
def pct(w, n): lo, hi = wilson(w, n); return f"{100*w/max(1,n):.1f}% [{100*lo:.1f}-{100*hi:.1f}] (n={n})"
def dist(xs):
    xs = sorted(xs); q = lambda p: xs[min(len(xs) - 1, int(p * len(xs)))]
    return f"P5 {q(.05)} · 중앙 {q(.5)} · 평균 {sum(xs)/len(xs):.1f} · P95 {q(.95)} · 최악1% {q(.99)} · 최대 {xs[-1]}"
TAG = __import__('os').environ.get('BAL_TAG', '')
def load(p): return [json.loads(l) for f in glob.glob(p.replace('*.jsonl', '*' + TAG + '.jsonl') if TAG else p) for l in open(f) if (TAG or '~' not in f)]
def gem():
    R = load('out/gem-mirror-*.jsonl')
    if R: gem_mirror(R)
    gem_policy()
def gem_mirror(R):
    print('## 주얼 — 보통 컴퓨터끼리'); print('멈춘 판:', sum(r['stall'] for r in R))
    for n in (2, 3, 4):
        S = [r for r in R if r['n'] == n]; print(f'{n}인: 판 길이(바퀴) {dist([r["rounds"] for r in S])}')
        print(f'  먼저 한 사람 승률 {pct(sum(r["win"] == r["first"] for r in S), len(S))} (공평하면 {100/n:.0f}%)')
        print('  자리별 승률', [pct(sum(r['win'] == i for r in S), len(S)) for i in range(n)])
        print(f'  이긴 사람 점수 {dist([r["pts"][r["win"]] for r in S])}')
    c = collections.Counter(r['winType'] for r in R); tot = sum(c.values()); print('이긴 사람이 제일 많이 산 타입:', {t: pct(c[t], tot) for t in 'fwgep'})
def gem_policy():
    R = load('out/gem-policy-*.jsonl'); print('## 주얼 — 전략끼리 (2인, 자리 번갈아)')
    m = collections.defaultdict(lambda: [0, 0])
    for r in R:
        a, b = r['pols']; w = r['pols'][r['win']]; key = tuple(sorted((a, b))); m[key][1] += 1; m[key][0] += (w == key[0])
    for k, (w, n) in sorted(m.items()): print(f'  {k[0]} vs {k[1]}: {k[0]} 승률 {pct(w, n)}')
def duel():
    R = load('out/duel-mirror-*.jsonl')
    if R: duel_mirror(R)
    duel_rest()
def duel_mirror(R):
    print('## 듀엘 — 보통 컴퓨터끼리'); print('멈춘 판:', sum(r['stall'] for r in R))
    S = [r for r in R if not r['stall']]; print('판 길이(차례 수, 양쪽 합)', dist([r['turns'] for r in S]))
    print('먼저 한 쪽 승률', pct(sum(r['win'] == r['first'] for r in S), len(S)))
    print('이긴 대장 남은 체력', dist([r['genHp'][r['win']] for r in S]))
    pl = collections.Counter(); wn = collections.Counter()
    for r in S:
        for s in (0, 1):
            for t, n in r['played'][s].items(): pl[t] += n; wn[t] += n if s == r['win'] else 0
    print('타입별: 낸 카드가 이긴 쪽 것이었던 비율', {t: pct(wn[t], pl[t]) for t in 'fwgepL'})
def duel_rest():
    R = load('out/duel-policy-*.jsonl'); print('## 듀엘 — 전략끼리'); m = collections.defaultdict(lambda: [0, 0])
    for r in R:
        if r['stall']: continue
        key = tuple(sorted(r['pols'])); w = r['pols'][r['win']]; m[key][1] += 1; m[key][0] += (w == key[0])
    for k, (w, n) in sorted(m.items()): print(f'  {k[0]} vs {k[1]}: {k[0]} 승률 {pct(w, n)}')
    R = load('out/duel-types-*.jsonl')
    if not R: return
    print('## 듀엘 — 한 타입 덱끼리 (행이 이길 확률)'); m = collections.defaultdict(lambda: [0, 0])
    for r in R:
        if r['stall']: continue
        a, b = r['decks']; w = r['decks'][r['win']]
        for x, y in ((a, b), (b, a)): m[(x, y)][1] += 1; m[(x, y)][0] += (w == x)
    T = 'fwgep'; print('     ' + '  '.join(f'{t:>14}' for t in T))
    for a in T: print(f'  {a}  ' + '  '.join(f'{(100*m[(a,b)][0]/m[(a,b)][1]):>5.1f}% ±{(100*(wilson(*m[(a,b)])[1]-wilson(*m[(a,b)])[0])/2):>4.1f}' if a != b else f'{"--":>14}' for b in T))
    for a in T:
        w = sum(m[(a, b)][0] for b in T if b != a); n = sum(m[(a, b)][1] for b in T if b != a); print(f'  {a} 전체 {pct(w, n)}')
def tft():
    R = load('out/tft-normal-*.jsonl')
    if R: tft_normal(R)
    tft_mixed()
def tft_normal(R):
    print('## 오토배틀 — 보통 컴퓨터 4명'); print('판 길이(라운드)', dist([r['rounds'] for r in R]))
    pl = collections.defaultdict(list); first = collections.Counter(); cnt = collections.Counter()
    for r in R:
        for i in range(4): pl[r['mainT'][i]].append(r['place'][i]); cnt[r['mainT'][i]] += 1; first[r['mainT'][i]] += r['place'][i] == 1
    print('주 타입별 1등 비율·평균 등수', {t: (pct(first[t], cnt[t]), round(sum(pl[t]) / len(pl[t]), 2)) for t in 'fwgep' if pl[t]})
def tft_mixed():
    R = load('out/tft-mixed-*.jsonl'); print('## 오토배틀 — 전략 섞어서 (공평하면 1등 25%, 평균 2.5등)')
    pl = collections.defaultdict(list); first = collections.Counter()
    for r in R:
        for i, p in enumerate(r['pols']): pl[p].append(r['place'][i]); first[p] += r['place'][i] == 1
    for p in sorted(pl, key=lambda p: sum(pl[p]) / len(pl[p])): print(f'  {p}: 1등 {pct(first[p], len(pl[p]))} · 평균 {sum(pl[p])/len(pl[p]):.2f}등')
for g in sys.argv[1:] or ['gem', 'duel', 'tft']:
    try: globals()[g]()
    except (ZeroDivisionError, ValueError, IndexError, KeyError) as e: print('(빠진 결과 건너뜀)', type(e).__name__)
    print()
