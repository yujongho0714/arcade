"""M-005 판 위 정보 정리 (2026-12-21~22, 마블 채팅 g5)
- 말: 캐릭터 그림이 안 보이던 것 고침(우리 캐릭터 bi_* 는 imgs 목록에 없었음). 그림 비율 그대로, 발이 받침 위.
- 말 머리 위 '★S+' 딱지와 도는 이모지 지움(옛 등급 표시).
- 돈 숫자(+465 / -440)를 말풍선 위에 그려서 가려지지 않게.
- 도시 칸 이름·소유 표시: MB.BOARD_STYLE 'O'(지금 그대로, 기본) | 'A' | 'B' | 'C' (시안 비교용, 종호 님이 고르면 기본값을 바꿈)
사용: python3 -I patch_ui_b1_board.py <html>
"""
import sys
P = sys.argv[1]
s = open(P, encoding='utf-8').read()
assert 'MB._boardFix' not in s, '이미 적용됨'

def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:80])
    s = s.replace(a, b)

# 1) 말 그림
rep("const tk = this.tokens[i], pObj = this.g.players[i], img = this.imgs[pObj.ch];",
    "const tk = this.tokens[i], pObj = this.g.players[i], img = (MB.tokImg && MB.tokImg(pObj.ch)) || this.imgs[pObj.ch];")
rep("""      if (img && img.complete && img.naturalWidth > 0) {
        c.drawImage(img, -size / 2, -size * .96, size, size);
      }""", """      if (img && img.complete && img.naturalWidth > 0) {
        const ih = size * 1.12, iw = ih * img.naturalWidth / img.naturalHeight;
        c.drawImage(img, -iw / 2, -ih + size * .06, iw, ih);
      }""")
# 2) S+ 딱지·이모지 지움
rep("""      c.fillText(CHAR_ORB, orbX, orbY);
      c.restore();
      /* 머리 위 미니 S+ 왕관 엠블럼 */""", """      c.restore();
      /* 머리 위 '★S+' 딱지는 지움 (M-005) */""")
rep("""      c.fillText('★S+', 0, -2);
      c.restore();""", """      c.restore();""")
rep("""      c.beginPath(); c.roundRect(-14, -9, 28, 13, 6); c.fill(); c.stroke();
      c.font = `900 9.5px ${FONT}`;""", """      c.font = `900 9.5px ${FONT}`;""")

# 3) 돈 숫자를 말풍선 뒤에 그림
a = """      for (let i = this.floaters.length - 1; i >= 0; i--) {
        const f = this.floaters[i]; f.age += dt;"""
i = s.index(a); j = s.index("      }\n", s.index("c.fillText(f.text, 0, 0); c.restore();", i)) + len("      }\n")
loop = s[i:j]; s = s[:i] + s[j:]
_a = "const y = f.y - E.out(Math.min(1, p * 1.6)) * 56,"
assert loop.count(_a) == 1
loop = loop.replace(_a, """let y = f.y - E.out(Math.min(1, p * 1.6)) * 56;
        for (const r of (this._bRects || [])) { if (Math.abs(f.x - r.x) < r.w / 2 + 40 && y > r.top - 6 && y - f.size < r.bot + 6) { y = r.top - 8; if (y - f.size < 70) { y = r.bot - 8; f.x = r.x + r.w / 2 + f.size * 1.6 > this.W - 8 ? r.x - r.w / 2 - f.size * 1.6 : r.x + r.w / 2 + f.size * 1.6; } } }
        const""")
rep("""    drawBubbles(c, dt) {
      for (let i = this.bubbles.length - 1; i >= 0; i--) {""", """    drawBubbles(c, dt) {
      this._drawBubbles0(c, dt);
      /* 돈 숫자는 말풍선 위에 (M-005) */
""" + loop + """    }
    _drawBubbles0(c, dt) {
      for (let i = this.bubbles.length - 1; i >= 0; i--) {""")

rep("""    _drawBubbles0(c, dt) {
      for (let i""", """    _drawBubbles0(c, dt) {
      this._bRects = [];
      for (let i""")
rep("        x = clamp(x, w / 2 + 8, this.W - w / 2 - 8);\n", "        x = clamp(x, w / 2 + 8, this.W - w / 2 - 8);\n        this._bRects.push({ x, w, top: y - h - 4, bot: y + 12 });\n")

# 4) 도시 칸 이름·소유
rep("""          cc.fillStyle = '#2b2644'; cc.font = `900 ${t.n.length > 2 ? 23 : 28}px ${FONT}`;
          cc.fillText(t.n, sx, sy - 6);""", """          const BS = MB.BOARD_STYLE || 'O', own = t.owner >= 0 ? PCOL[t.owner % PCOL.length] : null;
          cc.font = `900 ${t.n.length > 3 ? 22 : (t.n.length > 2 ? 26 : 30)}px ${FONT}`;
          if (BS === 'C') {
            const tw = cc.measureText(t.n).width + 14;
            cc.fillStyle = own || '#2b2644'; cc.beginPath(); cc.roundRect(sx - tw / 2, sy - 24, tw, 34, 8); cc.fill();
            cc.fillStyle = '#fff'; cc.fillText(t.n, sx, sy - 6);
          } else if (BS === 'O') { cc.fillStyle = '#2b2644'; cc.fillText(t.n, sx, sy - 6);
          } else {
            cc.lineJoin = 'round'; cc.lineWidth = 6; cc.strokeStyle = '#fffaf0'; cc.strokeText(t.n, sx, sy - 6);
            cc.fillStyle = '#2b2644'; cc.fillText(t.n, sx, sy - 6);
          }""")
rep("""      if (t.owner >= 0) {
        const oc = PCOL[t.owner % PCOL.length], o2 = .06;
        this.poly(c, this.P([[t.gx + o2, t.gy + o2], [t.gx + 1 - o2, t.gy + o2], [t.gx + 1 - o2, t.gy + 1 - o2], [t.gx + o2, t.gy + 1 - o2]], z), null, oc, 3.5);""",
"""      if (t.owner >= 0) {
        const oc = PCOL[t.owner % PCOL.length], o2 = .06, BS = MB.BOARD_STYLE || 'O';
        const _op = this.P([[t.gx + o2, t.gy + o2], [t.gx + 1 - o2, t.gy + o2], [t.gx + 1 - o2, t.gy + 1 - o2], [t.gx + o2, t.gy + 1 - o2]], z);
        if (BS === 'A') { c.save(); c.globalAlpha = .34; this.poly(c, _op, oc, null); c.restore(); }
        this.poly(c, _op, null, oc, BS === 'A' ? 4.5 : (BS === 'B' ? 6 : 3.5));
        if (BS === 'B') { const tp = this.tileScreen(t.i, z); c.save(); c.fillStyle = oc; c.strokeStyle = '#fff'; c.lineWidth = 2;
          const r = Math.max(5, this.U * .16); c.beginPath(); c.moveTo(tp.x, tp.y - r * 2.6); c.lineTo(tp.x, tp.y - r * .2); c.stroke();
          c.beginPath(); c.moveTo(tp.x, tp.y - r * 2.6); c.lineTo(tp.x + r * 1.5, tp.y - r * 2.05); c.lineTo(tp.x, tp.y - r * 1.5); c.closePath(); c.fill(); c.stroke(); c.restore(); }""")

# 말 그림 불러오기 (우리 캐릭터는 bi/*.webp, 옛 id는 짝 캐릭터 그림)
rep("  MB.View = View;\n", """  MB.View = View;
  MB._boardFix = true;
  MB._tokImgs = {};
  MB.tokImg = ch => {
    const id = (MB.SKIN && MB.SKIN[ch]) || ch, ci = MB.CHARS[id];
    if (!ci || !ci.img) return null;
    if (!MB._tokImgs[id]) { const im = new Image(); im.src = ci.img; MB._tokImgs[id] = im; }
    return MB._tokImgs[id];
  };
""")
open(P, 'w', encoding='utf-8').write(s)
print('ok')
