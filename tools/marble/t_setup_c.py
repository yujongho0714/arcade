import sys, asyncio, json
from playwright.async_api import async_playwright
PRE = sys.argv[1]; W = int(sys.argv[2]); H = int(sys.argv[3]); PAGE = sys.argv[4] if len(sys.argv) > 4 else 'zz_c.html'
FLOW = len(sys.argv) > 5
vis = "(id=>{const e=document.getElementById(id); return !!e && !e.classList.contains('hidden') && e.getBoundingClientRect().height>0})"
CHECK = """(()=>{const vw=innerWidth,vh=innerHeight;
 const els=[...document.querySelectorAll('#smC [data-smc-map],#smC [data-smc-mode],#smC .smc-look,#smC .smc-chg,#smC .smc-abil,#smC .smc-back,#smC .smc-go')].filter(e=>e.offsetParent&&getComputedStyle(e).display!='none');
 const small=els.map(e=>{const q=e.getBoundingClientRect();return [e.id||e.dataset.smcMap||e.dataset.smcMode||e.dataset.smcLook||e.className,q.width|0,q.height|0]}).filter(x=>x[1]<48||x[2]<48);
 const out=[...document.querySelectorAll('#smC .smc-wrap *')].filter(e=>e.offsetParent).map(e=>[e.className||e.tagName,e.getBoundingClientRect()]).filter(([n,q])=>q.bottom>vh+1||q.right>vw+1||q.left<-1).map(([n,q])=>[n,q.left|0,q.bottom|0]).slice(0,6);
 const pans=[...document.querySelectorAll('#smC .smc-pan, #smC .smc-foot')].filter(e=>e.offsetParent).map(e=>{const q=e.getBoundingClientRect();return [e.className.replace('smc-pan ',''),q.left|0,q.top|0,q.width|0,q.height|0]});
 return {small,out,pans,name:document.getElementById('smcName').textContent,ai:document.getElementById('smcAi').textContent,rule:document.getElementById('smcRule').textContent,
  sel:[...document.querySelectorAll('#smC .sel')].map(e=>e.dataset.smcMap||e.dataset.smcMode)}})()"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = await b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=2, is_mobile=True, has_touch=True)
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(f'http://127.0.0.1:8765/marble/{PAGE}'); await pg.wait_for_timeout(2500)
        await pg.evaluate("document.querySelector('[data-bi=\"bi_lupin\"]').click()"); await pg.wait_for_timeout(300)
        await pg.evaluate("document.getElementById('biSet').click()"); await pg.wait_for_timeout(900)
        r = {'first': await pg.evaluate(CHECK)}
        await pg.screenshot(path=PRE + '_a.png')
        if FLOW:
            await pg.click('[data-smc-map="water"]'); await pg.click('[data-smc-mode="2v2"]'); await pg.wait_for_timeout(200)
            r['afterPick'] = await pg.evaluate("[selectedMapDbg=document.querySelector('#mapBar .sel').dataset.map, document.querySelector('#modeBar .sel').dataset.mode, [...document.querySelectorAll('#smC .sel')].map(e=>e.dataset.smcMap||e.dataset.smcMode)]")
            await pg.click('#smcAiChg'); await pg.wait_for_timeout(300)
            r['aiwin'] = await pg.evaluate("(()=>{const q=[...document.querySelectorAll('#smcAiGrid button')].map(e=>e.getBoundingClientRect()); return [q.length, Math.min(...q.map(x=>x.width))|0, Math.min(...q.map(x=>x.height))|0, document.getElementById('smcAiDesc').innerText]})()")
            await pg.screenshot(path=PRE + '_ai.png')
            await pg.click('[data-smc-lv="6"]'); await pg.wait_for_timeout(200)
            r['ai6'] = await pg.evaluate("[document.getElementById('smcAiDesc').innerText, document.querySelector('#aiLvBar .sel b').innerText, localStorage.getItem('mb_ai_level')]")
            await pg.click('#smcAiOk'); await pg.wait_for_timeout(200)
            r['aiText'] = await pg.evaluate("document.getElementById('smcAi').innerText")
            await pg.screenshot(path=PRE + '_b.png')
            # 능력 → 캐릭터 창 → 뒤로 → 설정 창으로, 고른 값 그대로
            await pg.click('#smcAbil'); await pg.wait_for_timeout(500)
            r['abilToBi'] = await pg.evaluate(vis + "('biWin')")
            await pg.evaluate("document.getElementById('biWinBack').click()"); await pg.wait_for_timeout(500)
            r['backToSm'] = await pg.evaluate(vis + "('startModal')")
            r['kept'] = await pg.evaluate(CHECK)
            # 미리보기
            await pg.click('[data-smc-look="god"]'); await pg.wait_for_timeout(1500)
            r['theater'] = await pg.evaluate("[!!document.getElementById('demo3dBar'), document.getElementById('startModal').classList.contains('hidden')]")
                        # 돌아가기 → 캐릭터 고르기
            await pg.click('#d3Close'); await pg.wait_for_timeout(600)
            r['afterTheater'] = await pg.evaluate(vis + "('startModal')")
            r['afterTheaterSel'] = await pg.evaluate("[document.querySelector('#mapBar .sel').dataset.map, document.querySelector('#modeBar .sel').dataset.mode]")
            await pg.evaluate("document.getElementById('smcBack').click()"); await pg.wait_for_timeout(500)
            r['backToBi'] = await pg.evaluate(vis + "('biWin')")
            await pg.evaluate("document.getElementById('biGo').click()"); await pg.wait_for_timeout(500)
            r['reopen'] = await pg.evaluate(CHECK)
            await pg.evaluate("document.getElementById('smcGo').click()"); await pg.wait_for_timeout(3500)
            r['game'] = await pg.evaluate("[!!(MB.cur&&MB.cur.game), MB.cur&&MB.cur.game.players.length, MB.cur&&MB.cur.game.players.map(p=>p.ch).join(','), document.getElementById('startModal').classList.contains('hidden')]")
        print(json.dumps({'size': [W, H], **r, 'errors': errs[:3]}, ensure_ascii=False))
        await b.close()
asyncio.run(main())
