import asyncio, json, sys
from playwright.async_api import async_playwright
PAGE=sys.argv[1]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        r={}
        for W,H in [(360,640),(844,390)]:
            pg = await b.new_page(viewport={'width':W,'height':H}, device_scale_factor=2, is_mobile=True, has_touch=True)
            errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto(f'http://127.0.0.1:8765/marble/{PAGE}'); await pg.evaluate("localStorage.setItem('mb_rule','items')"); await pg.reload(); await pg.wait_for_timeout(2500)
            await pg.evaluate("document.getElementById('openStartModalBtn').click()"); await pg.wait_for_timeout(500)
            await pg.evaluate("document.getElementById('smcAbil').click()"); await pg.wait_for_timeout(600)
            r[f'{W}open']=await pg.evaluate("!document.getElementById('eqWin').classList.contains('hidden')")
            small=await pg.evaluate("[...document.querySelectorAll('#eqWin button, #eqWin .eq-cell, #eqWin .eq-sub')].filter(e=>e.offsetParent).map(e=>{const q=e.getBoundingClientRect();return [e.id||e.className,q.width|0,q.height|0]}).filter(x=>x[1]<44||x[2]<44)")
            await pg.screenshot(path=f'/tmp/eq_{W}.png')
            await pg.click('#eqGrid [data-eq-it="magnet"]'); await pg.wait_for_timeout(300); await pg.screenshot(path=f'/tmp/eq_{W}_pop.png')
            act=await pg.evaluate("document.getElementById('eqPopAct').innerText"); await pg.click('#eqPopAct'); await pg.wait_for_timeout(300)
            items=await pg.evaluate("[...document.querySelectorAll('#eqSlots [data-eq-it]')].map(e=>e.dataset.eqIt)")
            await pg.click('#eqDone'); await pg.wait_for_timeout(500)
            back=await pg.evaluate("!document.getElementById('startModal').classList.contains('hidden')")
            await pg.evaluate("document.getElementById('smcGo').click()"); await pg.wait_for_timeout(3500)
            g=await pg.evaluate("MB.cur.game.players[0].items||MB.cur.game.players[0].it||Object.keys(MB.cur.game.players[0])")
            r[str(W)]={'small':small,'act':act,'items':items,'backToSetup':back,'p0':str(g)[:160],'errors':errs[:2]}
            await pg.close()
        print(json.dumps(r,ensure_ascii=False)); await b.close()
asyncio.run(main())
