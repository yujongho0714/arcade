import asyncio, json, sys
from playwright.async_api import async_playwright
PAGE=sys.argv[1]
OLD=['왓슨','레오나르도','니르바나','바리','프시케','미라쥬','이안','헬렌','롤랑','카트리나','데니스']
CHK="""(OLD)=>{const vis=e=>{const r=e.getBoundingClientRect(); if(r.width<2||r.height<2) return false; let n=e; while(n&&n!==document.body){const s=getComputedStyle(n); if(s.display==='none'||s.visibility==='hidden'||n.classList.contains('hidden')||n.classList.contains('gone')) return false; n=n.parentElement;} return true;};
 const oldImgs=new Set(); const txt=document.body.innerText; return {badTxt:OLD.filter(n=>new RegExp(n+'(?![가-힣]*케이드)').test(txt)).map(n=>[n, (txt.match(new RegExp('.{0,12}'+n+'.{0,12}'))||[''])[0]]), dataImgs:[...document.querySelectorAll('img')].filter(i=>vis(i)&&i.src.startsWith('data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAQAAAAEACAMAAABrrFhUAAADAFBMVE')).length}}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        r={}
        pg = await b.new_page(viewport={'width':390,'height':844}, is_mobile=True, has_touch=True)
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(f'http://127.0.0.1:8765/marble/{PAGE}'); await pg.wait_for_timeout(2500)
        await pg.evaluate("localStorage.setItem('mb_rule','items')"); await pg.reload(); await pg.wait_for_timeout(2500)
        r['first']=await pg.evaluate(CHK,OLD)
        r['ruleChars']=await pg.evaluate("Object.values(MB.CHARS).filter(c=>!c.builtin&&!c.retired).map(c=>c.id+':'+c.name)")
        for k,js in [('charWin',"document.getElementById('navOpenChar')&&document.getElementById('navOpenChar').click()"),('itemWin',"document.getElementById('navOpenItem')&&document.getElementById('navOpenItem').click()"),('setup',"document.getElementById('openStartModalBtn').click()")]:
            await pg.evaluate(js); await pg.wait_for_timeout(700); r[k]=await pg.evaluate(CHK,OLD); await pg.screenshot(path=f'/tmp/rs_{k}.png')
        await pg.evaluate("document.querySelector('#modeBar [data-mode=\"4p\"]').click(); document.getElementById('startBtn').click()"); await pg.wait_for_timeout(3500)
        r['game']=await pg.evaluate(CHK,OLD); r['players']=await pg.evaluate("MB.cur.game.players.map(p=>p.ch+':'+MB.CHARS[p.ch].name)")
        await pg.screenshot(path='/tmp/rs_game.png')
        for a in ['nirvana','watson']:
            await pg.goto(f'http://127.0.0.1:8765/marble/{PAGE}?auto={a}&mode=4p'); await pg.wait_for_timeout(3500)
            r['auto_'+a]=await pg.evaluate("MB.cur&&MB.cur.game.players.map(p=>p.ch)")
        print(json.dumps(r,ensure_ascii=False)); print('errors',errs[:3]); await b.close()
asyncio.run(main())
