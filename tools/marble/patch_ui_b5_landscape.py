"""주사위 조작판 개편 (2026-12-23 종호 님: "무조건 가로 모드로 하게 해서 가운데 그럼 타일 안가림", 게이지 "무지개 줄무늬가 지저분, 아치 모양 자체가 별로")
- 가로 화면 강제: 세로면 '가로로 돌려 주세요' 창, 첫 터치 때 전체 화면+가로 고정 시도(안드로이드 크롬)
- 게이지: 아치(gArc) 대신 가로 막대(gBar, 틀 그림 art/a/gauge_bar_a01.webp 제미나이). 판 가운데 공원 안에만 들어가게 크기를 공원 크기로 맞춤. 무지개 줄무늬 없이 고를 수 있는 숫자만 밝게
사용: python3 -I patch_ui_b5_landscape.py <html>"""
import sys
P = sys.argv[1]; s = open(P, encoding='utf-8').read()
assert 'MB._landFix' not in s, '이미 적용됨'
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)

# 1) 공원 크기 재서 CSS 변수로
rep("          st.setProperty('--mx', m.x.toFixed(1) + 'px'); st.setProperty('--my', (m.y + gw * .1).toFixed(1) + 'px'); st.setProperty('--gw', gw.toFixed(1) + 'px');",
    """          st.setProperty('--mx', m.x.toFixed(1) + 'px'); st.setProperty('--my', (m.y + gw * .1).toFixed(1) + 'px'); st.setProperty('--gw', gw.toFixed(1) + 'px');
          { const l = this.proj(1, 8, 0), r = this.proj(8, 1, 0), tp = this.proj(1, 1, 0), bt = this.proj(8, 8, 0);
            st.setProperty('--pw', Math.abs(r.x - l.x).toFixed(1) + 'px'); st.setProperty('--ph', Math.abs(bt.y - tp.y).toFixed(1) + 'px'); st.setProperty('--pcy', m.y.toFixed(1) + 'px'); }""")

# 1-2) 가로 화면: 가운데 위 제목 띠 때문에 판이 작아지던 것 → 제목 띠는 왼쪽 위 카드 밑으로 옮기고 판을 크게
rep("      ['topbar', 'pc0', 'pc1'].forEach(id => {", "      (W > H ? ['pc0', 'pc1'] : ['topbar', 'pc0', 'pc1']).forEach(id => {")

# 2) 막대 게이지 + 자리
CSS = r'''
/* ===== 주사위 조작판: 공원 안 가로 막대 (2026-12-23) ===== */
body.myRoll #gArc{display:none!important}
body.myRoll #gauge{top:calc(var(--pcy) - var(--ph) * .22 - var(--pw) * .053)!important;width:calc(var(--pw) * .50)!important}
body.myRoll #gBar{display:block!important;box-sizing:border-box;border:0 solid transparent;border-left-width:calc(var(--pw) * .50 * .10);border-right-width:calc(var(--pw) * .50 * .10);aspect-ratio:480/91;height:auto;margin:0;border-radius:0;background:url(art/a/gauge_bar_a01.webp) center/100% 100% no-repeat border-box;box-shadow:none;overflow:visible;filter:drop-shadow(0 3px 4px rgba(0,0,0,.35))}
body.myRoll #gZones{display:none}
body.myRoll .gmark i{display:none}
body.myRoll .gmark b{top:0;bottom:0;display:flex;align-items:center;justify-content:center;left:-12px;width:24px;font-size:10px;color:rgba(255,255,255,.3)}
body.myRoll .gmark.active b{color:#ffe27a;font-size:13px;letter-spacing:-.5px}
body.myRoll #gNeedle{top:16%;bottom:16%;width:5px;margin-left:-2.5px;border-radius:3px;background:#fff;box-shadow:0 0 6px 2px rgba(255,240,180,.9)}
body.myRoll{--rbw:max(54px, calc(var(--pw) * .16))!important;--obw:48px!important}
body.myRoll #rollBtn{top:calc(var(--pcy) + var(--ph) * .20)!important}
body.myRoll #oddBtn,body.myRoll #evenBtn{top:calc(var(--pcy) + var(--ph) * .20)!important}
body.myRoll #oddBtn{left:calc(var(--mx) - var(--pw) * .19)!important}
body.myRoll #evenBtn{left:calc(var(--mx) + var(--pw) * .19)!important}
/* 가로 화면: 제목 띠를 왼쪽 위 카드 밑으로 */
@media (orientation:landscape){#banners{top:auto!important;bottom:calc(env(safe-area-inset-bottom) + 46px)!important;flex-direction:column-reverse!important}
#topbar{left:12px!important;right:auto!important;transform:none!important;top:calc(env(safe-area-inset-top) + 78px)!important;margin:0!important}}
/* 세로 화면이면 가로로 돌려 달라는 창 */
#rotAsk{display:none}
@media (orientation:portrait){#rotAsk{display:flex;position:fixed;inset:0;z-index:99990;background:#16305c url(art/a/sky_a01.webp) center/cover;flex-direction:column;align-items:center;justify-content:center;gap:18px;color:#fff;font-weight:900;text-align:center}
#rotAsk img{width:min(46vw,220px)}#rotAsk b{font-size:24px;text-shadow:0 2px 0 #1d3f7a}#rotAsk span{font-size:15px;opacity:.9}}
'''
i = s.rindex('</style>'); s = s[:i] + CSS + s[i:]
rep("  MB.View = View;\n", """  MB.View = View;
  MB._landFix = true;
  { const mk = () => { if (document.getElementById('rotAsk')) return; const d = document.createElement('div'); d.id = 'rotAsk';
      d.innerHTML = '<img src="art/a/rotate_a01.webp" alt=""><b>폰을 가로로 돌려 주세요</b><span>모두의마블은 가로 화면에서 해요</span>'; document.body.appendChild(d); };
    if (document.body) mk(); else addEventListener('DOMContentLoaded', mk);
    const lock = () => { try { const el = document.documentElement; const go = () => screen.orientation && screen.orientation.lock && screen.orientation.lock('landscape').catch(() => {});
      if (!document.fullscreenElement && el.requestFullscreen && matchMedia('(pointer:coarse)').matches) el.requestFullscreen().then(go).catch(() => {}); else go(); } catch (e) {} };
    addEventListener('pointerdown', lock, { once: true }); }
""")
open(P, 'w', encoding='utf-8').write(s); print('ok')
