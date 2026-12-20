"""모두의마블 내장형 시뮬레이터: 페이지를 열고 MB.Game을 그림 없이 AI끼리 돌린다.
사용: python3 sim.py <html> <판수> <모드 1v1|4p> [seed]"""
import sys, json, asyncio
from playwright.async_api import async_playwright

HTML, N, MODE = sys.argv[1], int(sys.argv[2]), sys.argv[3]
SEED = int(sys.argv[4]) if len(sys.argv) > 4 else 1

JS = r"""
async ([N, MODE, SEED]) => {
  function mulberry(a){return function(){a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;}}
  const ids = Object.keys(MB.BI_KITS || {});
  const out = { games: [], errors: [] };
  const count = MODE === '4p' ? 4 : (MODE === '3p' ? 3 : 2);
  for (let g = 0; g < N; g++) {
    const rng = mulberry(SEED * 100003 + g);
    const pool = ids.slice(); const chars = [];
    for (let k = 0; k < count; k++) chars.push(pool.splice(Math.floor(rng() * pool.length), 1)[0]);
    const ev = {}; let chain = 0, maxChain = 0, steps = 0;
    const io = {
      async emit(type, d) { ev[type] = (ev[type] || 0) + 1; if (d && d.kind) { const k='k_'+d.kind+'_'+(game.players[d.p]||{}).ch; ev[k]=(ev[k]||0)+1; } steps++; if (type === 'turnStart') { chain = 0; } if (type === 'teleport') { chain++; maxChain = Math.max(maxChain, chain); } if (steps > 200000) throw new Error('too many events'); },
      async ask() { return null; }, async rollDice() { return null; }
    };
    const game = new MB.Game({ chars, mode: MODE, items: [], subOpts: [], aiLevel: 4, io, rng, builtin: true });
    game.players.forEach(p => { p.ai = true; p.aiLv = 4; });
    try {
      await game.run();
      const assets = game.players.map(p => game.assets(p));
      out.games.push({ chars, order: game.order, win: game.winner.idx, reason: game.endReason || 'bankrupt', rounds: game.round, maxChain, ev, assets });
    } catch (e) {
      out.errors.push({ chars, msg: String(e && e.stack || e).slice(0, 400) });
    }
  }
  return out;
}
"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('file://' + HTML)
        await pg.wait_for_function('window.MB && MB.Game && MB.BI_KITS')
        res = await pg.evaluate(JS, [N, MODE, SEED])
        res['pageErrors'] = errs[:5]
        print(json.dumps(res, ensure_ascii=False))
        await b.close()

asyncio.run(main())
