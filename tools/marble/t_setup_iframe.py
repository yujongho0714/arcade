import asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        r={}
        for W,H in [(360,640),(844,390)]:
            pg = await b.new_page(viewport={'width':W,'height':H}, is_mobile=True, has_touch=True)
            errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto('http://127.0.0.1:8765/zz_if.html'); await pg.wait_for_timeout(3000)
            f = pg.frame_locator('#f'); fr = pg.frames[1]
            await fr.evaluate("document.getElementById('biSet').click()"); await pg.wait_for_timeout(600)
            q = await fr.evaluate("(()=>{const e=[...document.querySelectorAll('#smC .smc-pan,#smC .smc-foot,#smC .smc-go')].filter(e=>e.offsetParent).map(e=>e.getBoundingClientRect()); return [Math.max(...e.map(x=>x.bottom))|0, innerHeight]})()")
            await f.locator('[data-smc-mode="3p"]').click(); await f.locator('#smcAiChg').click(); await pg.wait_for_timeout(200)
            await pg.evaluate("history.back()"); await pg.wait_for_timeout(700)
            w1 = await fr.evaluate("[document.getElementById('smcAiWin').classList.contains('hidden'), !document.getElementById('startModal').classList.contains('hidden')]")
            await f.locator('#smcGo').click(); await pg.wait_for_timeout(3500)
            g = await fr.evaluate("[MB.cur.game.players.length, MB.cur.game.players.map(p=>p.ch).join(',')]")
            r[f'{W}x{H}']={'bottom':q,'backInIframe':w1,'game':g,'errors':errs[:2]}
            await pg.close()
        print(json.dumps(r,ensure_ascii=False)); await b.close()
asyncio.run(main())
