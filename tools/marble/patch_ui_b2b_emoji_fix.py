"""M-006 GPT 결과 검수 반영 (2026-12-23)
- 닫기 표시 ✕ 는 지우지 않음(빈 닫기 단추 방지)
- 화면 글자 감시: script·style·입력창·편집칸 안의 글자는 건드리지 않음
- 캔버스 measureText 도 같은 글자로 재서 가운데 맞춤·말풍선 폭이 어긋나지 않게
- 주인 색 명패: 흰 글자가 잘 보이게 명패 색을 조금 어둡게
사용: python3 -I patch_ui_b2b_emoji_fix.py <html>"""
import sys
P = sys.argv[1]; s = open(P, encoding='utf-8').read()
assert 'MB._emoFix2' not in s, '이미 적용됨'
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
rep('\\u2600-\\u2604\\u2607-\\u27BF', '\\u2600-\\u2604\\u2607-\\u2714\\u2716-\\u27BF')
rep("const fix = n => { if (n.nodeType === 3) { const v = n.nodeValue;",
    "const fix = n => { if (n.nodeType === 3) { const v = n.nodeValue; if (n.parentElement && n.parentElement.closest('script,style,textarea,input,[contenteditable]')) return;")
rep("if (n.nodeType !== 1 || n.tagName === 'SCRIPT' || n.tagName === 'STYLE' || n.tagName === 'TEXTAREA') return;",
    "if (n.nodeType !== 1 || n.closest && n.closest('script,style,textarea,input,[contenteditable]')) return;")
rep("    for (const fn of ['fillText', 'strokeText']) { const o = P2[fn];",
    """    { const om = P2.measureText; P2.measureText = function (t) { if (typeof t === 'string' && EM.test(t)) { EM.lastIndex = 0; t = t.replace(EM, '').replace(/\\s{2,}/g, ' ').trim(); } EM.lastIndex = 0; return om.call(this, t); }; }
    MB._emoFix2 = true;
    for (const fn of ['fillText', 'strokeText']) { const o = P2[fn];""")
rep("cc.fillStyle = own || '#2b2644';",
    "cc.fillStyle = own ? (h => { const v = parseInt(h.slice(1), 16), k = .72; return `rgb(${(v >> 16 & 255) * k | 0},${(v >> 8 & 255) * k | 0},${(v & 255) * k | 0})`; })(own) : '#2b2644';")
open(P, 'w', encoding='utf-8').write(s); print('ok')
