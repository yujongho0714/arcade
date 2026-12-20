import asyncio, json
from playwright.async_api import async_playwright
vis = "(id=>{const e=document.getElementById(id); return !!e && !e.classList.contains('hidden') && e.getBoundingClientRect().height>0})"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = await b.new_page(viewport={'width':360,'height':640}, is_mobile=True, has_touch=True)
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('http://127.0.0.1:8765/marble/zz_c.html'); await pg.wait_for_timeout(2500)
        await pg.evaluate("document.getElementById('biSet').click()"); await pg.wait_for_timeout(600)
        r={'open':await pg.evaluate(vis+"('startModal')")}
        await pg.click('#smcAiChg'); await pg.wait_for_timeout(200)
        await pg.go_back(); await pg.wait_for_timeout(500)
        r['back1']=[await pg.evaluate(vis+"('smcAiWin')"), await pg.evaluate(vis+"('startModal')")]
        await pg.go_back(); await pg.wait_for_timeout(500)
        r['back2']=[await pg.evaluate(vis+"('startModal')"), await pg.evaluate(vis+"('biWin')"), pg.url]
        # 화면 돌아가기 단추로 닫은 뒤 기록이 남지 않는지
        await pg.evaluate("document.getElementById('biGo').click()"); await pg.wait_for_timeout(500)
        h0=await pg.evaluate("history.length")
        await pg.click('#smcBack'); await pg.wait_for_timeout(600)
        r['uiBack']=[await pg.evaluate(vis+"('biWin')"), await pg.evaluate("history.state")]
        # 능력 창·미리보기에서 폰 뒤로 가기 → 설정 창
        await pg.evaluate("document.getElementById('biGo').click()"); await pg.wait_for_timeout(500)
        await pg.click('#smcAbil'); await pg.wait_for_timeout(500)
        await pg.go_back(); await pg.wait_for_timeout(600)
        r['abilBack']=[await pg.evaluate(vis+"('startModal')"), await pg.evaluate(vis+"('biWin')")]
        await pg.click('[data-smc-look="water"]'); await pg.wait_for_timeout(2500)
        await pg.go_back(); await pg.wait_for_timeout(800)
        r['lookBack']=[await pg.evaluate(vis+"('startModal')"), await pg.evaluate("!!document.getElementById('demo3dBar')")]
        await pg.click('#smcGo'); await pg.wait_for_timeout(3500)
        await pg.go_back(); await pg.wait_for_timeout(600)
        r['inGameBack']=await pg.evaluate("[!!(MB.cur&&MB.cur.game&&!MB.cur.game.aborted), [...document.querySelectorAll('div')].filter(e=>e.offsetParent&&/나갈까요/.test(e.innerText)&&e.innerText.length<200).length>0, location.href]")
        print(json.dumps(r,ensure_ascii=False), errs[:3]); await b.close()
asyncio.run(main())
