"""시연 끝까지 재생 검사 (3D, 그리고 THREE를 막아 2D 대체 경로도). 화면 글자를 계속 모아 금지어·이모지 찾기
사용: python3 t_theater_full.py <페이지> <3d|2d> [시작번호] [개수]"""
import asyncio, json, sys
from playwright.async_api import async_playwright
PAGE=sys.argv[1]; MODE=sys.argv[2]; START=int(sys.argv[3]) if len(sys.argv)>3 else 0; CNT=int(sys.argv[4]) if len(sys.argv)>4 else 99
BAD=['왓슨','레오나르도','니르바나','바리 ','프시케','미라쥬','이안 ','헬렌','롤랑','카트리나','데니스','로켓엔진','홈파티','닌자','스파이','건틀렛','파라오','레이서','가이드북','가북','곰돌이','확성기','성주','글러브','상속문서','재벌','마그네틱','헤르메스','국세청','괴도','행템','주컨','풀덱','행운아이템','보조옵션','공방','undefined','NaN']
GRAB="""(()=>{const vis=e=>{const r=e.getBoundingClientRect(); if(r.width<2||r.height<2) return false; let n=e; while(n&&n!==document.body){const s=getComputedStyle(n); if(s.display==='none'||s.visibility==='hidden'||n.classList.contains('hidden')||n.classList.contains('gone')) return false; n=n.parentElement;} return true;};
 const out=[]; const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT); let t; while((t=w.nextNode())){ const v=t.nodeValue.trim(); if(!v) continue; const p=t.parentElement; if(!p||p.closest('script,style')) continue; if(vis(p)) out.push(v);} return out.join('\\n')})()"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = await b.new_page(viewport={'width':390,'height':844}, is_mobile=True, has_touch=True)
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(f'http://127.0.0.1:8765/marble/{PAGE}'); await pg.evaluate("localStorage.setItem('mb_rule','items')"); await pg.reload(); await pg.wait_for_timeout(2500)
        ids=await pg.evaluate("[...['katrina','dennis','rolland','helen','psyche','mirage','white_leonardo','watson'].map(x=>['char',x]), ...Object.keys(MB.ITEM_NEW).map(x=>['item',x])]")
        ids=ids[START:START+CNT]
        hits={}; emo=[]; ended=0; secs=[]
        for mode,i in ids:
            await pg.goto(f'http://127.0.0.1:8765/marble/{PAGE}'); await pg.wait_for_timeout(1800)
            if MODE=='2d': await pg.evaluate("(()=>{ MB.View = function(){ throw new Error('2D 시험'); }; })()")
            await pg.evaluate(f"MB.openSkillTheater('{mode}','{i}')")
            txt=''; done=False
            for k in range(80):
                await pg.wait_for_timeout(1000); t=await pg.evaluate(GRAB); txt+='\n'+t
                if '시연 끝' in t: done=True; secs.append(k); break
            ended+=done
            if MODE=='2d':
                v=await pg.evaluate("(()=>{const e=document.getElementById('skillTheaterModal'); return !!e && !e.classList.contains('hidden') && e.getBoundingClientRect().height>0})()")
                if not v: hits.setdefault('NOT_2D',[]).append(f'{mode}:{i}')
            for w in BAD:
                if w in txt: hits.setdefault(w,[]).append(f'{mode}:{i}')
            if await pg.evaluate("t=>/[\\u{1F000}-\\u{1FAFF}\\u2600-\\u27BF\\u2B00-\\u2BFF]/u.test(t)", txt):
                m=await pg.evaluate("t=>{const r=/.{0,12}[\\u{1F000}-\\u{1FAFF}\\u2600-\\u27BF\\u2B00-\\u2BFF].{0,12}/u.exec(t);return r&&r[0]}", txt); emo.append(f'{mode}:{i}:{m}')
        print(json.dumps({'is2d':await pg.evaluate("!!document.querySelector('.st-cutin-banner, #theater2d, .step-tag')"),'mode':MODE,'count':len(ids),'ended':ended,'maxSec':max(secs) if secs else None,'hits':hits,'emoji':emo,'errors':errs[:3]},ensure_ascii=False)); await b.close()
asyncio.run(main())
