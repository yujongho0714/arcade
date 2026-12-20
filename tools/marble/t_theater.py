"""아이템 규칙 시연(캐릭터 8·아이템 25) 화면 글자 검사: 시연을 열고 몇 초 동안 화면 글자를 모아 옛 이름·이모지·undefined 찾기
사용: python3 t_theater.py <페이지 이름(marble/ 아래)> [초]"""
import asyncio, json, sys
from playwright.async_api import async_playwright
PAGE=sys.argv[1]; SEC=float(sys.argv[2]) if len(sys.argv)>2 else 6
BAD=['왓슨','레오나르도','니르바나','바리 ','프시케','미라쥬','이안 ','헬렌','롤랑','카트리나','데니스','로켓엔진','홈파티','닌자','스파이','건틀렛','파라오','레이서','가이드북','가북','곰돌이','확성기','성주','글러브','상속문서','재벌','트램폴린','마그네틱','헤르메스','국세청','괴도','행템','주컨','풀덱','행운아이템','보조옵션','undefined','NaN']
GRAB="""(()=>{const vis=e=>{const r=e.getBoundingClientRect(); if(r.width<2||r.height<2) return false; let n=e; while(n&&n!==document.body){const s=getComputedStyle(n); if(s.display==='none'||s.visibility==='hidden'||n.classList.contains('hidden')) return false; n=n.parentElement;} return true;};
 return [...document.querySelectorAll('#demo3dBar,#cutinWrap,#banners,#hud .log,#hud')].filter(vis).map(e=>e.innerText).join('\\n')})()"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = await b.new_page(viewport={'width':390,'height':844}, is_mobile=True, has_touch=True)
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(f'http://127.0.0.1:8765/marble/{PAGE}'); await pg.evaluate("localStorage.setItem('mb_rule','items')"); await pg.reload(); await pg.wait_for_timeout(2500)
        ids=await pg.evaluate("[...['katrina','dennis','rolland','helen','psyche','mirage','white_leonardo','watson'].map(x=>['char',x]), ...Object.keys(MB.ITEM_NEW).map(x=>['item',x])]")
        hits={}; emo=[]; opened=0
        for mode,i in ids:
            await pg.evaluate(f"(()=>{{const b=document.getElementById('demo3dBar'); if(b) b.querySelector('#d3Close')&&b.querySelector('#d3Close').click();}})()")
            await pg.wait_for_timeout(300)
            await pg.evaluate(f"MB.openSkillTheater('{mode}','{i}')")
            txt=''
            for k in range(int(SEC)):
                await pg.wait_for_timeout(1000); txt+='\n'+await pg.evaluate(GRAB)
            if await pg.evaluate("!!document.getElementById('demo3dBar')"): opened+=1
            for w in BAD:
                if w in txt: hits.setdefault(w,[]).append(f'{mode}:{i}')
            if await pg.evaluate("t=>/[\\u{1F000}-\\u{1FAFF}\\u2600-\\u27BF\\u2B00-\\u2BFF]/u.test(t)", txt): emo.append(f'{mode}:{i}')
        print(json.dumps({'count':len(ids),'opened':opened,'hits':hits,'emoji':emo,'errors':errs[:3]},ensure_ascii=False)); await b.close()
asyncio.run(main())
