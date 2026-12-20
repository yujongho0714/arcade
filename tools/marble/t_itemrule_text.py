"""아이템 규칙 글자 검사: 아이템 규칙으로 AI끼리 여러 판 돌리며 게임이 내보내는 모든 글자(emit 내용·말풍선·질문 창)를 모아
옛 캐릭터 이름·옛 아이템 이름·줄임말·이모지·undefined를 찾는다. 아이템 25개·보조 능력 6개를 판마다 돌려 끼움.
사용: python3 t_itemrule_text.py <html 절대경로> <판수> <1v1|3p|4p|2v2> [seed]
출력: 발동한 캐릭터·아이템 수, 걸린 글자(앞뒤 문맥), 오류"""
import sys, json, asyncio
from playwright.async_api import async_playwright

HTML, N, MODE = sys.argv[1], int(sys.argv[2]), sys.argv[3]
SEED = int(sys.argv[4]) if len(sys.argv) > 4 else 1

JS = r"""
async ([N, MODE, SEED]) => {
  function mulberry(a){return function(){a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;}}
  const ids = ['katrina','dennis','rolland','helen','psyche','mirage','white_leonardo','watson'];
  const ITEMS = Object.keys(MB.ITEMS), SUBS = Object.keys(MB.SUB_OPTS);
  const BAD = ['왓슨','레오나르도','니르바나','바리 ','바리[','프시케','미라쥬','이안 ','이안[','헬렌','롤랑','카트리나','데니스',
    '로켓엔진','홈파티','닌자','스파이','건틀렛','파라오','레이서','최첨단','빨간딱지','가이드북','가북','곰돌이','확성기','성주','글러브','블랙홀 증폭','상속문서','재벌','트램폴린','마그네틱','위조된','왕관','헤르메스','독수리','힐링','국세청','괴도','행템','주컨','풀덱','천찢','행운아이템','보조옵션','공방','undefined','NaN','[object'];
  const EMO = /[\u{1F000}-\u{1FAFF}\u2600-\u27BF\u2B00-\u2BFF]/u;
  const hits = {}, seenText = new Set(); const fired = {};
  const scan = (txt, where) => { if (!txt) return; const t = String(txt).replace(/<[^>]+>/g, ' '); if (seenText.has(t)) return; seenText.add(t);
    for (const w of BAD) { const i = t.indexOf(w); if (i >= 0) { const k = w + ' @' + where; if (!hits[k]) hits[k] = t.slice(Math.max(0, i - 25), i + 25); } }
    const shown = MB.noEmo(t); if (EMO.test(shown)) { const k = 'EMOJI(화면) @' + where; if (!hits[k]) hits[k] = shown.slice(0, 60); } };
  const walk = (o, where, d = 0) => { if (o == null || d > 4) return; if (typeof o === 'string') return scan(o, where);
    if (Array.isArray(o)) return o.forEach(x => walk(x, where, d + 1)); if (typeof o === 'object') for (const k of Object.keys(o)) { if (k === 'img' || k === 'src') continue; walk(o[k], where, d + 1); } };
  const out = { games: 0, errors: [] };
  const count = MODE === '4p' || MODE === '2v2' ? 4 : (MODE === '3p' ? 3 : 2);
  for (let g = 0; g < N; g++) {
    const rng = mulberry(SEED * 100003 + g);
    const pool = ids.slice(); const chars = [];
    for (let k = 0; k < count; k++) chars.push(pool.splice(Math.floor(rng() * pool.length), 1)[0]);
    const items = []; const ip = ITEMS.slice(); for (let k = 0; k < 4; k++) items.push(ip.splice(Math.floor(rng() * ip.length), 1)[0]);
    const subs = []; const sp = SUBS.slice(); for (let k = 0; k < 2; k++) subs.push(sp.splice(Math.floor(rng() * sp.length), 1)[0]);
    const io = {
      async emit(type, d) { fired[type] = (fired[type] || 0) + 1; walk(d, type); },
      async ask(p, q) { walk(q, 'ask'); return null; }, async rollDice() { return null; }, async say(p, t) { scan(t, 'say'); }
    };
    let game;
    try {
      game = new MB.Game({ chars, mode: MODE, items, subOpts: subs, aiLevel: 1 + (g % 7), io, rng, builtin: false });
      game.players.forEach(p => { p.ai = true; p.aiLv = 4; });
      const origSay = game.say ? game.say.bind(game) : null;
      if (origSay) game.say = async (p, t, ...r) => { scan(t, 'game.say'); return origSay(p, t, ...r); };
      await game.run(); out.games++;
      game.players.forEach(p => (p.items || []).forEach(it => { fired['item_' + it] = (fired['item_' + it] || 0); }));
    } catch (e) { out.errors.push({ chars, items, msg: String(e && e.stack || e).slice(0, 300) }); }
  }
  const all = [...seenText].join('\n');
  out.itemNotSeen = Object.values(MB.ITEMS).filter(it => MB.ITEM_NEW && MB.ITEM_NEW[it.id] && !all.includes(it.name)).map(it => it.name);
  out.subNotSeen = Object.values(MB.SUB_OPTS).filter(o => o.name && !all.includes(o.name)).map(o => o.name);
  out.charNotSeen = ids.filter(id => !all.includes(MB.CHARS[id].name)).map(id => MB.CHARS[id].name);
  out.hits = hits; out.kinds = Object.keys(fired).filter(k => !k.startsWith('item_')).length; out.texts = seenText.size;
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
        await pg.wait_for_function('window.MB && MB.Game && MB.ITEM_NEW')
        res = await pg.evaluate(JS, [N, MODE, SEED])
        res['pageErrors'] = errs[:5]
        print(json.dumps(res, ensure_ascii=False, indent=1))
        await b.close()

asyncio.run(main())
