"""가로 고정 GPT 결과검수 반영 (2026-12-23)
- 전체 화면+가로 고정 시도를 pointerdown 한 번 → click 때마다(성공할 때까지). 터치는 손을 뗄 때 허락이 생김
- '가로로 돌려 주세요' 창에 '화면 자동 회전이 꺼져 있으면 켜 주세요' 줄과 '나가기' 단추(뒤로) 추가 (아이폰은 가로 고정 기능이 없음)
사용: python3 -I patch_ui_b5c_rotate.py <html>"""
import sys
P = sys.argv[1]; s = open(P, encoding='utf-8').read()
assert 'MB._rotFix2' not in s
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
rep("<b>폰을 가로로 돌려 주세요</b><span>모두의마블은 가로 화면에서 해요</span>",
    "<b>폰을 가로로 돌려 주세요</b><span>모두의마블은 가로 화면에서 해요</span><span>화면 자동 회전이 꺼져 있으면 켜 주세요</span><button type=\"button\" id=\"rotOut\">나가기</button>")
rep("document.body.appendChild(d); };", "document.body.appendChild(d); const o = d.querySelector('#rotOut'); if (o) o.onclick = () => history.back(); };")
rep("    addEventListener('pointerdown', lock, { once: true }); }",
    "    MB._rotFix2 = true;\n    addEventListener('click', () => { if (!(screen.orientation && /landscape/.test(screen.orientation.type) && document.fullscreenElement)) lock(); }, true); }")
i = s.rindex('</style>')
s = s[:i] + "#rotAsk #rotOut{margin-top:6px;min-width:140px;min-height:48px;border:0;border-radius:14px;background:url(art/a/btn_cream_a01.webp) center/100% 100% no-repeat;color:#5a3a12;font-size:18px;font-weight:900}\n" + s[i:]
open(P, 'w', encoding='utf-8').write(s); print('ok')
