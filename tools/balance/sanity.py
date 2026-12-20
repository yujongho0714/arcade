"""손으로 계산한 값과 시뮬레이터 값을 맞춰 봐요 (다르면 다른 숫자는 믿지 않아요)."""
import asyncio, os
from playwright.async_api import async_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); H = open(os.path.join(HERE, 'harness.js')).read()
B = 'http://localhost:8766/arcade/'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(); await pg.goto(B + 'gem/index.html'); await pg.wait_for_timeout(500); await pg.add_script_tag(content=H); await pg.evaluate('BAL.GEM.setup()')
        r = await pg.evaluate("""async()=>{ BAL.GEM.pol=['normal','normal']; CFG.n=1; start(); const tot=()=>['f','w','g','e','p','m'].reduce((a,t)=>a+G.bank[t]+G.seats.reduce((x,s)=>x+s.tok[t],0),0);
          const t0=tot(); const b0=G.bank.f; doTake(G.turn,['f','w','g']); return {expectTotal:4*5+5, total:t0, bankF_before:b0, bankF_after:G.bank.f}; }""")
        print('GEM 주얼 총량 (2인: 색마다 4 x5 + 마스터볼 5 = 25):', r)
        pg = await b.new_page(); await pg.goto(B + 'duel/index.html'); await pg.wait_for_timeout(500); await pg.add_script_tag(content=H); await pg.evaluate('BAL.DUEL.setup()')
        r = await pg.evaluate("""async()=>{ BAL.DUEL.pol=['normal','normal']; BAL.DUEL.played=[{},{}]; window.DUEL_AUTO=false; window.FIRST=0; await start(); const a=G.pl[0].mana; window.aiTurn=()=>{}; endTurn(); await BAL.drain(()=>G.turn===1&&G.no===2&&G.pl[1].mana>0, 50);
           return {first_mana:a, expect_first:2, second_mana:G.pl[1].mana, expect_second:2+TV('secondMana'), hands:[G.pl[0].hand.length,G.pl[1].hand.length], genHp:[gen(0).hp,gen(1).hp]}; }""")
        print('DUEL 첫 차례 마나·손패:', r)
        pg = await b.new_page(); await pg.goto(B + 'tft/index.html'); await pg.wait_for_timeout(500); await pg.add_script_tag(content=H); await pg.evaluate('BAL.TFT.setup()')
        r = await pg.evaluate("""async()=>{ await K.loadDex(); G={round:0,pls:[0,1,2,3].map(newPlayer),pool:{},deadOrder:[]}; UNITS.forEach(u=>G.pool[u.i]=TV('poolSize')[u.cost]);
           G.pls.forEach(p=>p.ai=false); nextRound(); const g1=G.pls[1].gold; G.pls[1].gold=23; G.pls[1].streak=2; nextRound(); return {round1_gold:g1, expect1:4, round2_gold:G.pls[1].gold, expect2:23+5+2+1, lvl:G.pls[1].lvl, xp:G.pls[1].xp, expect_lvl3:'lvl 3, xp 0'}; }""")
        print('TFT 골드·레벨:', r)
        await b.close()
asyncio.run(main())
