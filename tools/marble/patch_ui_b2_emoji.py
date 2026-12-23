"""M-006 판(캔버스)에 그려지는 이모지 없애기 (2026-12-23, 마블 채팅 g5)
- 캔버스 글자: 그릴 때 이모지를 빼고, 이모지만 있던 글자는 그리지 않음 (★ ☆ 는 남김, 랜드마크 표시)
- '신의 손 BLOCK' 방패 안 손 이모지 → 판 그림의 신의 손 석상(art/a/sp_hand_a01.webp)
- 캐릭터 머리 위 능력 배지: 이모지 대신 그 능력의 아이템 그림. 그림이 없으면 배지를 그리지 않음
- 날아가는 능력 구슬: 아이템 그림이 있으면 그림, 없으면 빛 구슬만
사용: python3 -I patch_ui_b2_emoji.py <html>"""
import sys
P = sys.argv[1]
s = open(P, encoding='utf-8').read()
assert 'MB._emoFix' not in s, '이미 적용됨'

def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)

# 1) 신의 손 BLOCK 방패
rep("        c.fillText('✋', hp.x, hp.y + 1);",
    "        { const _h = MB.pic && MB.pic('art/a/sp_hand_a01.webp'); if (_h && _h.complete && _h.naturalWidth) { const hs = this.U * .40, hw = hs * _h.naturalWidth / _h.naturalHeight; c.drawImage(_h, hp.x - hw / 2, hp.y - hs * .55, hw, hs); } }")

# 2) 머리 위 능력 배지
rep("""        c.beginPath(); c.arc(0, 0, size * 0.28, 0, 6.3); c.fill(); c.stroke();
        c.font = `${Math.round(size * 0.34)}px ${FONT}`;
        c.textAlign = 'center'; c.textBaseline = 'middle';
        c.fillText(tk.actIcon || '✨', 0, 2);""", """        const _ap = MB.pic && MB.pictureFor ? MB.pic(MB.pictureFor(tk.actLabel)) : null;
        if (_ap && _ap.complete && _ap.naturalWidth) {
          c.beginPath(); c.arc(0, 0, size * 0.28, 0, 6.3); c.fill(); c.stroke();
          const ab = size * 0.44; c.drawImage(_ap, -ab / 2, -ab / 2, ab, ab);
        }""")

# 3) 날아가는 구슬
rep("        c.fillText(o.icon, 0, 1);",
    "        { const _op = MB.pic && MB.pictureFor ? MB.pic(MB.pictureFor(o.label || '')) : null; if (_op && _op.complete && _op.naturalWidth) { const ob = 26; c.drawImage(_op, -ob / 2, -ob / 2, ob, ob); } }")
rep("""          icon: icon || '✨', color: cHex, age: 0, life: 0.68""", """          icon: icon || '✨', label: label || '', color: cHex, age: 0, life: 0.68""")

# 5) 카드 찢기 연출: 카드 이모지 → 아이템 그림(있을 때만), 가위 이모지 지움
rep("      const inner = `<div class=\"tc-in\"><i>${c.icon}</i><b>${c.name}</b></div>`;",
    "      const _tp = MB.pictureFor ? MB.pictureFor(c.name) : '';\n      const inner = `<div class=\"tc-in\">${_tp ? `<i><img src=\"${_tp}\" alt=\"\" style=\"width:1.3em;height:1.3em;object-fit:contain\"></i>` : ''}<b>${c.name}</b></div>`;")
rep('<div class="tc-cut">✂️</div>`;', '`;')

# 4) 캔버스 글자에서 이모지 빼기 (그림 캐시 함수와 같이)
rep("  MB._citemFix = true;\n", """  MB._citemFix = true;
  MB._emoFix = true;
  MB._pics = {};
  MB.pic = src => { if (!src) return null; if (!MB._pics[src]) { const im = new Image(); im.src = src; MB._pics[src] = im; } return MB._pics[src]; };
  { const EM = /[\\u{1F000}-\\u{1FAFF}\\u2300-\\u23FF\\u2600-\\u2604\\u2607-\\u27BF\\u2B00-\\u2BFF\\uFE0F\\u200D\\u20E3]/gu, P2 = CanvasRenderingContext2D.prototype;
    for (const fn of ['fillText', 'strokeText']) { const o = P2[fn];
      P2[fn] = function (t, ...r) { if (typeof t === 'string' && EM.test(t)) { EM.lastIndex = 0; t = t.replace(EM, '').replace(/\\s{2,}/g, ' ').trim(); if (!t) return; } EM.lastIndex = 0; return o.call(this, t, ...r); }; }
    /* 화면 글자(메뉴·창·말풍선 등)에서도 이모지를 뺌: 새로 생기거나 바뀌는 글자를 지켜봄 */
    const fix = n => { if (n.nodeType === 3) { const v = n.nodeValue; if (v && EM.test(v)) { EM.lastIndex = 0; n.nodeValue = v.replace(EM, '').replace(/^\\s+/, ''); } EM.lastIndex = 0; return; }
      if (n.nodeType !== 1 || n.tagName === 'SCRIPT' || n.tagName === 'STYLE' || n.tagName === 'TEXTAREA') return;
      const w = document.createTreeWalker(n, NodeFilter.SHOW_TEXT); let x; while ((x = w.nextNode())) fix(x); };
    MB.noEmoDom = fix;
    const go = () => { fix(document.body); new MutationObserver(ms => { for (const m of ms) { if (m.type === 'characterData') fix(m.target); else m.addedNodes.forEach(fix); } })
      .observe(document.body, { childList: true, subtree: true, characterData: true }); };
    if (document.body) go(); else addEventListener('DOMContentLoaded', go); }
""")
open(P, 'w', encoding='utf-8').write(s)
print('ok')
