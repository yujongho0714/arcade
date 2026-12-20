import json, sys, math
from collections import Counter, defaultdict
for f in sys.argv[1:]:
    r = json.load(open(f))
    G = r['games']
    print('==', f, 'games', len(G), 'errors', len(r['errors']), r.get('pageErrors'))
    for e in r['errors'][:3]: print('  ERR', e['chars'], e['msg'][:200])
    print('  end:', dict(Counter(g['reason'] for g in G)))
    rs = sorted(g['rounds'] for g in G)
    if rs: print('  rounds P5/med/P95/max', rs[len(rs)//20], rs[len(rs)//2], rs[len(rs)*19//20], rs[-1])
    print('  max teleport chain/turn', max(g['maxChain'] for g in G))
    w = Counter(); n = Counter(); seat = Counter()
    for g in G:
        for c in g['chars']: n[c] += 1
        w[g['chars'][g['win']]] += 1; seat[g['win']] += 1
    k = len(G[0]['chars']) if G else 2
    print('  seat wins', dict(seat), ' fair', round(100/k,1))
    pos = Counter(); posn = Counter()
    for g in G:
        od = g.get('order') or list(range(len(g['chars'])))
        for j, pi in enumerate(od):
            posn[j] += 1
            if pi == g['win']: pos[j] += 1
    print('  win by turn position (1st..):', [f"{100*pos[j]/posn[j]:.1f}%" for j in sorted(posn)])
    for c in sorted(n, key=lambda c: -w[c]/n[c]):
        p = w[c]/n[c]; ci = 1.96*math.sqrt(p*(1-p)/n[c])
        print(f'  {c:14s} {100*p:5.1f}% ±{100*ci:4.1f}  (n={n[c]})')
