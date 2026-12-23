"""화면 이모지 검사 (M-006): 실제 화면으로 게임을 자동 진행하면서
- 캔버스에 그려지는 글자(fillText/strokeText)
- 화면에 보이는 글자(DOM, 보이는 것만)
에서 이모지를 모은다. 기본 규칙 4인전 + 아이템 규칙 4인전, 그리고 메뉴 창들.
사용: python3 t_screen_emoji.py <페이지 이름, 예 index.html> [게임마다 초=90]
출력: {이모지 들어간 글자: [어디서, 몇 번]}"""
import sys, json, asyncio
from playwright.async_api import async_playwright
PAGE = sys.argv[1]; SEC = int(sys.argv[2]) if len(sys.argv) > 2 else 90
HOOK = r"""(() => {
  const EMO = /[\u{1F000}-\u{1FAFF}\u2600-\u2604\u2607-\u2714\u2716-\u27BF\u2B00-\u2BFF\u2300-\u23FF]/u;
  window.__emo = {};
  const rec = (t, w) => { t = String(t); if (!EMO.test(t)) return; const k = t.slice(0, 50) + ' @' + w; window.__emo[k] = (window.__emo[k] || 0) + 1; };
  for (const fn of ['fillText', 'strokeText']) { const o = CanvasRenderingContext2D.prototype[fn];
    CanvasRenderingContext2D.prototype[fn] = function (t, ...r) { rec(t, 'canvas'); return o.call(this, t, ...r); }; }
  window.__scanDom = (where) => { const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n;
    while ((n = w.nextNode())) { const e = n.parentElement; if (!e || !e.checkVisibility({ opacityProperty: true, visibilityProperty: true })) continue;
      const r = e.getBoundingClientRect(); if (r.width < 1 || r.height < 1) continue;
      const cx = Math.min(innerWidth - 1, Math.max(0, r.x + r.width / 2)), cy = Math.min(innerHeight - 1, Math.max(0, r.y + r.height / 2)); const top = document.elementFromPoint(cx, cy);
      if (getComputedStyle(e).pointerEvents !== 'none' && (!top || !(top === e || e.contains(top) || top.contains(e)))) continue; if (+getComputedStyle(e).fontSize.replace('px','') < 2) continue; if (getComputedStyle(e).visibility === 'hidden' || +getComputedStyle(e).opacity === 0) continue;
      rec(n.nodeValue.trim(), 'dom:' + where + ':' + (e.id || e.className || e.tagName).toString().slice(0, 30)); }
    /* 빈 단추: 보이는데 글자도 그림도 없음 */
    for (const b of document.querySelectorAll('button,[role=button]')) { const r = b.getBoundingClientRect(); if (r.width < 4 || r.height < 4 || !b.checkVisibility || !b.checkVisibility({ opacityProperty: true, visibilityProperty: true })) continue;
      const tx = (b.innerText || '').trim(), pic = b.querySelector('img,svg,canvas') || [b, ...b.querySelectorAll('*')].some(x => { const cs = getComputedStyle(x); const a = getComputedStyle(x, '::after'), bf = getComputedStyle(x, '::before'); return [(x !== b ? cs.backgroundImage : ''), a.backgroundImage, bf.backgroundImage, a.webkitMaskImage || '', bf.webkitMaskImage || ''].some(v => v && v.includes('url(')); });
      if (!tx && !pic) { const k = 'EMPTY-BUTTON ' + (b.id || b.className || '').toString().slice(0, 30) + ' @' + where; window.__emo[k] = (window.__emo[k] || 0) + 1; } } };
})()"""
async def game(pg, rule):
    await pg.goto(f'http://127.0.0.1:8765/marble/{PAGE}'); await pg.wait_for_timeout(2500)
    await pg.evaluate(f"localStorage.setItem('mb_rule','{rule}')")
    await pg.reload(); await pg.wait_for_timeout(2500)
    await pg.evaluate("__scanDom('home')")
    await pg.evaluate("document.getElementById('biGo') && document.getElementById('biGo').click()"); await pg.wait_for_timeout(600)
    await pg.evaluate("__scanDom('pick')")
    await pg.evaluate("const e=document.getElementById('eqDone'); if(e&&e.offsetParent){__scanDom('equip'); e.click();}"); await pg.wait_for_timeout(600)
    await pg.evaluate("__scanDom('setup')")
    await pg.evaluate("const b=document.querySelector('[data-smc-mode=\"4p\"]'); b&&b.click()"); await pg.wait_for_timeout(300)
    await pg.evaluate("MB.practice.auto=true; document.getElementById('smcGo').click()")
    for k in range(SEC // 3):
        await pg.wait_for_timeout(3000)
        await pg.evaluate(f"__scanDom('{rule}')")
        await pg.evaluate("(()=>{const e=[...document.querySelectorAll('.tp-c,.tp-go,.tp-skip')].filter(x=>x.offsetParent)[0]; if(e){e.click();}})()")
    await pg.evaluate("document.getElementById('menuBtn').click()"); await pg.wait_for_timeout(800); await pg.evaluate(f"__scanDom('{rule}-menu')")
    btns = await pg.evaluate("[...document.querySelectorAll('button')].filter(b=>b.offsetParent&&b.id!=='menuBtn').map((b,i)=>b.id||('#'+i))")
    names = await pg.evaluate("[...document.querySelectorAll('button')].filter(b=>b.offsetParent&&b.id!=='menuBtn').map(b=>b.innerText.slice(0,12))")
    print(rule, 'menu buttons', list(zip(btns, names))[:12])
    for bid, nm in list(zip(btns, names))[:12]:
        if not bid.startswith('#') and not any(w in nm for w in ['나가','그만','종료','처음']):
            await pg.evaluate(f"(()=>{{const b=document.getElementById('{bid}'); b&&b.click();}})()"); await pg.wait_for_timeout(700)
            await pg.evaluate(f"__scanDom('{rule}-menu-{bid}')")
            await pg.screenshot(path=f'/home/claude/work/m5/menu_{rule}_{bid}.png')
    r = await pg.evaluate("window.__emo"); return r
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = await b.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=1, is_mobile=True, has_touch=True)
        await pg.add_init_script(HOOK)  # 페이지보다 먼저 걸어서, 페이지가 고친 뒤의 글자를 봄
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        out = {}
        await pg.goto(f'http://127.0.0.1:8765/marble/{PAGE}'); await pg.wait_for_timeout(500)
        for rule in ['builtin', 'items']:
            for k, v in (await game(pg, rule)).items(): out[k] = out.get(k, 0) + v
        print(json.dumps(out, ensure_ascii=False, indent=0)); print('errors', errs[:3]); await b.close()
asyncio.run(main())
