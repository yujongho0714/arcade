"""규칙 전환 5번 + 장비 조합 9가지 + 3D 시연 실패 때 캐릭터 고르기로 (아이템 규칙 열린 상태)
사용: python3 t_rules.py <페이지>"""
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
        r={'toggle':[]}
        for k in range(5):
            await pg.evaluate("document.getElementById('biGo').click()"); await pg.wait_for_timeout(400)
            if await pg.evaluate(vis+"('eqWin')"): await pg.evaluate("document.getElementById('eqDone').click()"); await pg.wait_for_timeout(400)
            before=await pg.evaluate("document.getElementById('smcRule').innerText")
            await pg.evaluate("document.getElementById('smcRuleChg').click()"); await pg.wait_for_timeout(300)
            after=await pg.evaluate("document.getElementById('smcRule').innerText")
            await pg.evaluate("document.getElementById('smcBack').click()"); await pg.wait_for_timeout(500)
            bi=await pg.evaluate("[document.getElementById('biName').innerText, document.querySelectorAll('#biList .bw-ab').length, document.getElementById('biGo').innerText.split('\\n')[0], localStorage.getItem('mb_rule')]")
            r['toggle'].append([before,after]+bi)
        # 장비 조합 (아이템 규칙)
        if await pg.evaluate("localStorage.getItem('mb_rule')")!='items':
            await pg.evaluate("document.getElementById('biGo').click()"); await pg.wait_for_timeout(300); await pg.evaluate("document.getElementById('smcRuleChg').click(); document.getElementById('smcBack').click()"); await pg.wait_for_timeout(400)
        r['combos']=[]
        for ni in [0,1,4]:
            for ns in [0,1,2]:
                await pg.goto(f'http://127.0.0.1:8765/marble/{PAGE}'); await pg.wait_for_timeout(2000)
                await pg.evaluate("document.getElementById('biGo').click()"); await pg.wait_for_timeout(400)
                # 모두 빼기
                await pg.evaluate("""(()=>{for(let k=0;k<6;k++){const e=document.querySelector('#eqSlots .eqn-slot.on'); if(!e) break; e.click(); document.getElementById('eqPopAct').click();}
                  for(let k=0;k<3;k++){const s=[...document.querySelectorAll('#eqSubGrid .eq-cell.sel')][0]; if(!s) break; s.click(); document.getElementById('eqPopAct').click();}})()""")
                await pg.evaluate(f"""(()=>{{const ids=['magnet','bubble','glove','crown']; for(let k=0;k<{ni};k++){{document.querySelector('#eqGrid [data-eq-it="'+ids[k]+'"]').click(); document.getElementById('eqPopAct').click();}}
                  const ss=['island80','buildPayback']; for(let k=0;k<{ns};k++){{document.querySelector('#eqSubGrid [data-eq-sub="'+ss[k]+'"]').click(); document.getElementById('eqPopAct').click();}}}})()""")
                shown=await pg.evaluate("[[...document.querySelectorAll('#eqSlots .eqn-slot')].map(e=>e.dataset.eqIt||''), [...document.querySelectorAll('#eqSubs .eqn-sub img')].map(i=>i.src.split('/').pop().replace('_a01.webp','').replace('sub_','')), document.getElementById('eqCount').innerText]")
                await pg.evaluate("document.getElementById('eqDone').click()"); await pg.wait_for_timeout(400)
                setup=await pg.evaluate("[...document.querySelectorAll('#smcAbRow .smc-ab b')].map(e=>e.innerText)")
                await pg.evaluate("document.getElementById('smcGo').click()"); await pg.wait_for_timeout(3000)
                real=await pg.evaluate("[MB.cur.game.players[0].items, MB.cur.game.players[0].subs||MB.cur.game.players[0].subOpts]")
                r['combos'].append({'n':[ni,ns],'shown':shown,'setup':setup,'real':real})
        # 3D 실패 → 캐릭터 고르기
        await pg.goto(f'http://127.0.0.1:8765/marble/{PAGE}'); await pg.wait_for_timeout(2000)
        await pg.evaluate("MB.View=function(){throw new Error('x')}; MB.openSkillTheater('item','magnet')"); await pg.wait_for_timeout(2000)
        r['fail3d']=[await pg.evaluate(vis+"('biWin')"), await pg.evaluate(vis+"('skillTheaterModal')"), await pg.evaluate("!document.getElementById('select').classList.contains('gone')")]
        print(json.dumps(r,ensure_ascii=False,indent=0)); print('errors',[e for e in errs if 'x' != e][:3]); await b.close()
asyncio.run(main())
