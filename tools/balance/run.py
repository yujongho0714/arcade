"""밸런스 시뮬레이션 실행기. 사용: python3 tools/balance/run.py <game> <scenario> <runs> [workers]
게임 페이지를 열고 harness.js를 넣어 게임 규칙 코드를 그대로 돌려요. 판마다 JSONL 한 줄 (seed·commit 포함)."""
import asyncio, json, sys, subprocess, os, time
from playwright.async_api import async_playwright
BASE = os.environ.get('BAL_BASE', 'http://localhost:8766/arcade/')
HERE = os.path.dirname(os.path.abspath(__file__))
HARNESS = open(os.path.join(HERE, 'harness.js')).read()
COMMIT = subprocess.run(['git', 'rev-parse', '--short', 'HEAD'], cwd=HERE, capture_output=True, text=True).stdout.strip()
DIRTY = bool(subprocess.run(['git', 'status', '--porcelain'], cwd=HERE, capture_output=True, text=True).stdout.strip())
PAGES = {'gem': 'gem/index.html', 'duel': 'duel/index.html', 'tft': 'tft/index.html'}

def jobs(game, scen, runs):
    """(seed, args) 목록 — 시드는 1부터 차례로, 자리·전략은 시드로 돌려요."""
    out = []
    if game == 'gem':
        if scen == 'mirror':      # 보통 컴퓨터끼리, 2·3·4인
            for n in (2, 3, 4):
                for s in range(1, runs + 1): out.append((n * 100000 + s, [n, ['normal'] * n]))
        elif scen == 'coach':     # 가이드 따라 하기 (예전·지금) vs 보통 컴퓨터, 2인
            for a in ('coach_old', 'coach'):
                for s in range(1, runs + 1): out.append((700000 + s, [2, [a, 'normal']]))
        elif scen == 'policy':    # 2인 전략 대결 (자리 바꿔 가며)
            P = ['random', 'easy', 'normal', 'hard']
            for i, a in enumerate(P):
                for b in P[i + 1:]:
                    for s in range(1, runs + 1): out.append((hash((a, b)) % 1000 * 100000 + s, [2, [a, b] if s % 2 else [b, a]]))
    elif game == 'duel':
        if scen == 'mirror':
            for s in range(1, runs + 1): out.append((s, [['normal', 'normal'], None]))
        elif scen == 'coach':     # 가이드 따라 하기 (예전·지금, 자리 0) vs 보통 컴퓨터
            for a in ('coach_old', 'coach'):
                for s in range(1, runs + 1): out.append((710000 + s, [[a, 'normal'], None]))
        elif scen == 'policy':
            P = ['random', 'rush', 'normal']
            for i, a in enumerate(P):
                for b in P[i + 1:]:
                    for s in range(1, runs + 1): out.append((50000 + s + 1000 * i, [[a, b] if s % 2 else [b, a], None]))
        elif scen == 'types':     # 한 타입 덱끼리 5x5
            T = ['f', 'w', 'g', 'e', 'p']
            for i, a in enumerate(T):
                for b in T[i + 1:]:
                    for s in range(1, runs + 1): out.append((900000 + s, [['normal', 'normal'], [a, b] if s % 2 else [b, a]]))
    elif game == 'tft':
        P = ['normal', 'mono_f', 'mono_w', 'mono_g', 'mono_e', 'mono_p', 'econ', 'reroll']
        for s in range(1, runs + 1):
            import random; r = random.Random(s)
            if scen == 'coach':
                for a in ('coach_old', 'coach'): out.append((s, [[a, 'normal', 'normal', 'normal']]))
            else: out.append((s, [r.sample(P, 4) if scen == 'mixed' else ['normal'] * 4]))
    return out

async def worker(pg, game, q, f):
    while q:
        sd, args = q.pop()
        if game == 'gem': r = await pg.evaluate('([s,n,p]) => BAL.GEM.game(s,n,p)', [sd] + args)
        elif game == 'duel': r = await pg.evaluate('([s,p,d]) => BAL.DUEL.game(s,p,d)', [sd] + args)
        else: r = await pg.evaluate('([s,p]) => BAL.TFT.game(s,p)', [sd] + args)
        r['commit'] = COMMIT + ('+dirty' if DIRTY else ''); f.write(json.dumps(r, ensure_ascii=False) + '\n')

async def main():
    game, scen, runs = sys.argv[1], sys.argv[2], int(sys.argv[3]); W = int(sys.argv[4]) if len(sys.argv) > 4 else 2
    os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
    tag = os.environ.get('BAL_TAG', ''); path = os.path.join(HERE, 'out', f'{game}-{scen}-{COMMIT}{tag}.jsonl')
    q = jobs(game, scen, runs)[::-1]; total = len(q); t0 = time.time()
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get('BAL_CHROME') or None); pages = []
        for _ in range(W):
            pg = await b.new_page(); errs = []; pg.on('pageerror', lambda e: print('PAGE ERROR', e))
            await pg.goto(BASE + PAGES[game]); await pg.wait_for_timeout(600)
            await pg.add_script_tag(content=HARNESS); await pg.evaluate(f'BAL.{ {"gem":"GEM","duel":"DUEL","tft":"TFT"}[game] }.setup()')
            if os.environ.get('BAL_PRE'): await pg.evaluate(os.environ['BAL_PRE'])
            pages.append(pg)
        with open(path, 'w') as f:
            await asyncio.gather(*[worker(pg, game, q, f) for pg in pages])
        errs = await pages[0].evaluate('BAL.ERR.slice(0,5)')
        await b.close()
    print(f'{total} runs -> {path} ({time.time() - t0:.0f}s) errors: {errs}')

asyncio.run(main())
