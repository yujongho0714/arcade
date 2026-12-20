"""모두의마블 게임 중 글자 정리 (patch_ui_a9_eqwin 뒤) - 2026-12-21
GPT 검수: 아이템 규칙을 열기 전 실제 발동 말풍선·띠·컷인에 이모지·옛 이름 0건.
- 능력 컷인·띠·판 위 말풍선·3D 능력 표시의 글자에서 이모지 빼기(MB.noEmo), 컷인 동그라미 이모지 → 아이템·보조 능력 그림(이름이 글자에 있으면), 없으면 비움
- 컷인 제목 '스킬 · 행운아이템 발동' → '능력 발동', 남은 옛 이름 '로켓엔진' 등
- 두 규칙 모두 적용(캐릭터 능력 규칙의 띠·말풍선도 이모지가 빠짐)
사용: python3 -I patch_ui_a9b_text.py marble/index.html
"""
import sys
path = sys.argv[1]
s = open(path, encoding='utf-8').read()
assert 'MB.pictureFor' not in s, 'already patched'


def rep(a, b, count=1):
    global s
    n = s.count(a)
    assert n == count, (n, a[:120])
    s = s.replace(a, b)

rep("ui.cutin(who, '스킬 · 행운아이템 발동', d.text, ic);", "ui.cutin(who, '능력 발동', d.text, ic);")
rep("const setTxt = (tag, msg) => { bar.querySelector('#d3Tag').textContent = tag; bar.querySelector('#d3Msg').innerHTML = msg; };",
    "const setTxt = (tag, msg) => { bar.querySelector('#d3Tag').textContent = MB.noEmo(tag); bar.querySelector('#d3Msg').innerHTML = MB.noEmo(msg); };", 2)
for a, b in [('로켓엔진 미발동성장', '쑥쑥 망치 다음 기회'), ('라인 마그네틱 흡입', '줄 끌어오기'), ('보조옵션 [공격/방어 무력화]', '공격 막기 방패'), ('완벽 방어!', '막았어요!'), ('보조옵션 [최건장 페이백]', '동전 크레인'), ('행운아이템', '아이템'), ('트램폴린 효과로', '폴짝 발판 효과로'), ('트램폴린을 밟고', '폴짝 발판을 밟고'), ('두배 풍차·트램폴린', '두배 풍차·폴짝 발판'), ('트램폴린/몽글', '폴짝 발판/몽글')]:
    n = s.count(a); s = s.replace(a, b); print(a, n)

JS = r'''
  /* [게임 중 글자 정리] 이모지 빼고, 컷인 그림은 아이템·보조 능력 그림으로 (2026-12-21) */
  MB.pictureFor = txt => { const t = String(txt || '');
    for (const id of Object.keys(MB.ITEMS || {})) { const it = MB.ITEMS[id]; if (it.img && it.name && t.includes(it.name)) return it.img; }
    for (const id of Object.keys(MB.SUB_OPTS || {})) { const o = MB.SUB_OPTS[id]; if (o.img && o.name && t.includes(o.name)) return o.img; }
    return ''; };
  { const U = MB.UI.prototype, oc = U.cutin, ob = U.banner;
    U.cutin = function (pIdx, title, sub, icon) { const pic = MB.pictureFor(sub);
      const r = oc.call(this, pIdx, MB.noEmo(title), MB.noEmo(sub), pic ? `<img src="${pic}" alt="" style="width:100%;height:100%;object-fit:contain">` : ' ');
      return r; };
    U.banner = function (text, kind, ms) { return ob.call(this, MB.noEmo(text), kind, ms); };
    const V = MB.View.prototype, ov = V.bubble, op = V.playSkillAction;
    V.bubble = function (pi, text, ms) { return ov.call(this, pi, MB.noEmo(text), ms); };
    V.playSkillAction = function (pi, icon, label, col, t) { return op.call(this, pi, ' ', MB.noEmo(label), col, t); };
  }
'''
rep("""  MB.UI = UI;""", """  MB.UI = UI;""" + JS)
open(path, 'w', encoding='utf-8').write(s)
print('ok')
