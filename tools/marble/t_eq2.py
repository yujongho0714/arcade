import asyncio, json, sys
from playwright.async_api import async_playwright
PAGE=sys.argv[1]
vis = "(id=>{const e=document.getElementById(id); return !!e && !e.classList.contains('hidden') && e.getBoundingClientRect().height>0})"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = await b.new_page(viewport={'width':360,'height':640}, device_scale_factor=2, is_mobile=True, has_touch=True)
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(f'http://127.0.0.1:8765/marble/{PAGE}'); await pg.evaluate("localStorage.setItem('mb_rule','items');localStorage.setItem('mb_pick_items','rolland')"); await pg.reload(); await pg.wait_for_timeout(2500)
        r={'biOpen':await pg.evaluate(vis+"('biWin')"), 'biName':await pg.evaluate("document.getElementById('biName').innerText")}
        await pg.screenshot(path='/tmp/ie_bi.png')
        await pg.evaluate("document.querySelector('#biStrip [data-bi=\"psyche\"]').click()"); await pg.wait_for_timeout(300)
        r['switch']=await pg.evaluate("[document.getElementById('biName').innerText, localStorage.getItem('mb_pick_items')]")
        await pg.evaluate("document.getElementById('biGo').click()"); await pg.wait_for_timeout(500)
        r['eqOpen']=await pg.evaluate(vis+"('eqWin')")
        # 모두 빼기 → 기본 표시
        await pg.evaluate("for(const id of [...document.querySelectorAll('#eqSlots [data-eq-it]')].map(e=>e.dataset.eqIt)){document.querySelector('#eqSlots [data-eq-it=\"'+id+'\"]').click(); document.getElementById('eqPopAct').click();}")
        await pg.wait_for_timeout(300); r['emptyLabel']=await pg.evaluate("document.getElementById('eqCount').innerText")
        await pg.screenshot(path='/tmp/ie_empty.png')
        await pg.evaluate("document.querySelector('[data-eq-sublist]').click()"); await pg.wait_for_timeout(300)
        r['subPop']=await pg.evaluate(vis+"('eqSubPop')"); await pg.screenshot(path='/tmp/ie_sub.png')
        await pg.evaluate("document.querySelector('#eqSubGrid [data-eq-sub=\"island80\"]').click()"); await pg.wait_for_timeout(200)
        r['subAct']=await pg.evaluate("document.getElementById('eqPopAct').innerText")
        await pg.evaluate("history.back()"); await pg.wait_for_timeout(500)
        r['back1']=[await pg.evaluate(vis+"('eqPop')"), await pg.evaluate(vis+"('eqSubPop')"), await pg.evaluate(vis+"('eqWin')")]
        await pg.evaluate("history.back()"); await pg.wait_for_timeout(500)
        r['back2']=[await pg.evaluate(vis+"('eqWin')"), await pg.evaluate(vis+"('biWin')")]
        await pg.evaluate("document.getElementById('biGo').click()"); await pg.wait_for_timeout(400); await pg.evaluate("document.getElementById('eqDone').click()"); await pg.wait_for_timeout(500)
        r['doneToSetup']=await pg.evaluate(vis+"('startModal')")
        await pg.evaluate("document.getElementById('smcBack').click()"); await pg.wait_for_timeout(500); r['setupBackToBi']=await pg.evaluate(vis+"('biWin')")
        await pg.evaluate("document.getElementById('biGo').click()"); await pg.wait_for_timeout(400); await pg.evaluate("document.getElementById('eqDone').click()"); await pg.wait_for_timeout(400); await pg.evaluate("document.getElementById('smcGo').click()"); await pg.wait_for_timeout(3500)
        r['game']=await pg.evaluate("[MB.cur.game.players[0].ch, MB.cur.game.players[0].items, MB.cur.game.players[0].subs||MB.cur.game.players[0].subOpts]")
        print('R',json.dumps(r,ensure_ascii=False), errs[:3]); await b.close()
asyncio.run(main())
