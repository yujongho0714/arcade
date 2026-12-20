import asyncio, json, sys
from playwright.async_api import async_playwright
PAGE=sys.argv[1]
vis = "(id=>{const e=document.getElementById(id); return !!e && !e.classList.contains('hidden') && e.getBoundingClientRect().height>0})"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = await b.new_page(viewport={'width':360,'height':640}, is_mobile=True, has_touch=True)
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(f'http://127.0.0.1:8765/marble/{PAGE}'); await pg.wait_for_timeout(2500)
        L=[]
        for k in range(3):
            await pg.evaluate("document.getElementById('biGo').click()"); await pg.wait_for_timeout(500)
            await pg.evaluate("document.getElementById('smcGo').click()"); await pg.wait_for_timeout(3000)
            await pg.evaluate("history.back()"); await pg.wait_for_timeout(600)
            ec=await pg.evaluate(vis+"('exitConfirm')")
            await pg.evaluate("document.getElementById('exitLeaveBtn').click()"); await pg.wait_for_timeout(1200)
            L.append([await pg.evaluate("history.length"), ec, await pg.evaluate(vis+"('biWin')")])
        print(PAGE, json.dumps(L), errs[:2]); await b.close()
asyncio.run(main())
