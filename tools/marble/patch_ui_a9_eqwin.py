"""모두의마블 아이템 장착 창 새 디자인 #eqWin (patch_ui_a8b_items 뒤) - 2026-12-21
GPT 사전기획 5번 규격(360x640): 위 56 얼굴·이름·뒤로 / 장착한 아이템 4칸 88 / 보조 능력 2칸 + 추천 장착 64 / 분류 48 / 목록 4열 스크롤 / 아래 장착 완료 64
- 설정 창 C2와 같은 재질: 하늘 배경, Kenney 밝은 판(CC0), 고른 것만 파랑, 글자 남색, 이모지·금테 없음
- 아이템을 누르면 그림·이름·효과와 '끼우기/빼기' 작은 창
- 기능은 원래 창과 같은 배열(pickedItems·pickedSubs)을 씀. 원래 #itemWin은 지우지 않음
사용: python3 -I patch_ui_a9_eqwin.py marble/index.html
"""
import sys
path = sys.argv[1]
s = open(path, encoding='utf-8').read()
assert 'id="eqWin"' not in s, 'already patched'
assert 'MB.ITEM_NEW' in s, 'patch_ui_a8b_items 먼저'


def rep(a, b, count=1):
    global s
    n = s.count(a)
    assert n == count, (n, a[:120])
    s = s.replace(a, b)

HTML = '''
  <div id="eqWin" class="hidden">
    <div class="eq-wrap">
      <div class="eq-head">
        <button class="eq-back" id="eqBack" aria-label="뒤로">뒤로</button>
        <img id="eqFace" src="" alt="">
        <div class="eq-ht"><b>아이템 끼우기</b><span id="eqName"></span></div>
      </div>
      <div class="eq-pan eqn-slots"><div class="eq-lab">끼운 아이템 <em id="eqCount"></em></div><div class="eqn-slotrow" id="eqSlots"></div></div>
      <div class="eq-pan eqn-subs"><div class="eqn-subrow" id="eqSubs"></div><button class="eq-rec" id="eqRec">추천대로 끼우기</button></div>
      <div class="eq-tabs" id="eqTabs"></div>
      <div class="eq-pan eq-list"><div class="eqn-grid" id="eqGrid"></div></div>
      <button class="eq-done" id="eqDone">다 끼웠어요</button>
    </div>
    <div id="eqPop" class="hidden">
      <div class="eq-pan eq-popbox">
        <div class="eq-poptop"><img id="eqPopImg" src="" alt=""><div><b id="eqPopName"></b><span id="eqPopTag"></span></div></div>
        <div class="eq-popdesc" id="eqPopDesc"></div>
        <div class="eq-popbtns"><button class="eq-btn-grey" id="eqPopClose">닫기</button><button class="eq-btn-blue" id="eqPopAct"></button></div>
      </div>
    </div>
  </div>
'''
rep('''  <div id="startModal" class="hidden">''', HTML + '''  <div id="startModal" class="hidden">''')

JS = r'''
  /* ===== [아이템 끼우기 창 #eqWin] (patch_ui_a9_eqwin, 2026-12-21) ===== */
  {
    const TABS = [['all', '전체'], ['pull', '불러오기'], ['bankrupt', '통행료'], ['build', '건설'], ['ctl', '주사위']];
    let tab = 'all', popId = null, popSub = false;
    const eq = {};
    eq.render = () => {
      const ch = MB.CHARS[picked] || {};
      $('eqFace').src = ch.img || ''; $('eqName').textContent = ch.name || '';
      $('eqCount').textContent = `${pickedItems.length}/4`;
      $('eqSlots').innerHTML = [0, 1, 2, 3].map(k => { const id = pickedItems[k], it = MB.ITEMS[id];
        return it ? `<div class="eqn-slot on" data-eq-it="${id}"><img src="${it.img}" alt=""><b>${it.name}</b></div>` : `<div class="eqn-slot"><i>빈칸</i></div>`; }).join('');
      $('eqSubs').innerHTML = [0, 1].map(k => { const id = pickedSubs[k], o = MB.SUB_OPTS[id];
        return o ? `<div class="eqn-sub" data-eq-sub="${id}"><img src="${o.img}" alt=""><b>${o.name}</b></div>` : `<div class="eqn-sub"><i>빈칸</i></div>`; }).join('');
      $('eqTabs').innerHTML = TABS.map(([k, t]) => `<button class="eq-tab${k === tab ? ' sel' : ''}" data-eq-tab="${k}">${t}</button>`).join('');
      $('eqGrid').innerHTML = Object.values(MB.ITEMS).filter(it => MB.ITEM_NEW[it.id] && (tab === 'all' || ITEM_CAT[it.id] === tab))
        .map(it => `<div class="eq-cell${pickedItems.includes(it.id) ? ' sel' : ''}" data-eq-it="${it.id}"><img src="${it.img}" alt=""><b>${it.name}</b></div>`).join('');
      document.querySelectorAll('#eqWin [data-eq-it]').forEach(e => e.onclick = () => eq.pop(e.dataset.eqIt, false));
      document.querySelectorAll('#eqWin [data-eq-sub]').forEach(e => e.onclick = () => eq.pop(e.dataset.eqSub, true));
      document.querySelectorAll('#eqWin [data-eq-tab]').forEach(e => e.onclick = () => { MB.sfx('click'); tab = e.dataset.eqTab; eq.render(); $('eqGrid').parentElement.scrollTop = 0; });
    };
    eq.pop = (id, sub) => {
      const o = sub ? MB.SUB_OPTS[id] : MB.ITEMS[id]; if (!o) return;
      MB.sfx('click'); popId = id; popSub = sub;
      $('eqPopImg').src = o.img; $('eqPopName').textContent = o.name; $('eqPopTag').textContent = sub ? '보조 능력' : (o.tag || '');
      $('eqPopDesc').textContent = o.desc;
      const on = (sub ? pickedSubs : pickedItems).includes(id), full = !sub && !on && pickedItems.length >= 4;
      $('eqPopAct').textContent = on ? '빼기' : (full ? '첫 칸과 바꾸기' : '끼우기');
      $('eqPop').classList.remove('hidden');
    };
    $('eqPopAct').onclick = () => {
      const arr = popSub ? pickedSubs : pickedItems, max = popSub ? 2 : 4, i = arr.indexOf(popId);
      if (i >= 0) arr.splice(i, 1); else { if (arr.length >= max) arr.shift(); arr.push(popId); }
      MB.sfx('click'); $('eqPop').classList.add('hidden'); renderItems(); renderSubs(); renderDeckPreview(); eq.render();
    };
    $('eqPopClose').onclick = () => { MB.sfx('click'); $('eqPop').classList.add('hidden'); };
    $('eqPop').onclick = e => { if (e.target === $('eqPop')) $('eqPop').classList.add('hidden'); };
    $('eqRec').onclick = () => { const rec = CHAR_RECOMMEND[picked]; if (!rec) return;
      pickedItems.splice(0, pickedItems.length, ...rec.items); pickedSubs.splice(0, pickedSubs.length, ...rec.subs);
      MB.sfx('skill'); renderItems(); renderSubs(); renderDeckPreview(); eq.render(); };
    const close = () => { $('eqPop').classList.add('hidden'); $('eqWin').classList.add('hidden'); if (MB._fromSm) { MB._fromSm = false; MB._fromBi = !!MB._smFromBi; openStartModal(); } };
    $('eqBack').onclick = () => { MB.sfx('click'); close(); };
    $('eqDone').onclick = () => { MB.sfx('click'); close(); };
    MB.openEqWin = () => { ['charWin', 'itemWin', 'startModal', 'biWin'].forEach(k => { const e = $(k); if (e) e.classList.add('hidden'); });
      tab = 'all'; eq.render(); $('eqWin').classList.remove('hidden'); };
    MB.eqRender = eq.render;
  }
'''
rep("""  $('subPresetDef').onclick = () => {""", JS + """  $('subPresetDef').onclick = () => {""")
# 아이템 규칙이 열려 있을 때 '아이템 바꾸기'는 새 창으로
rep("""  function openItemWin(tabMode) {
    if (!MB.ITEM_RULE_OPEN) return;""", """  function openItemWin(tabMode) {
    if (!MB.ITEM_RULE_OPEN) return;
    if (MB.openEqWin) { MB.sfx('click'); MB.openEqWin(); return; }""")

CSS = r'''
/* ===== [아이템 끼우기 창 #eqWin] (2026-12-21, GPT 규격) 그림: marble/art/items(제미나이), 판: Kenney UI Pack CC0 ===== */
#eqWin{position:fixed;inset:0;z-index:950;background:url(art/a/sky_a01.webp) center/cover #8fc8ef;font-family:"Pretendard","Noto Sans KR","Noto Sans CJK KR",sans-serif;color:#20304B}
#eqWin.hidden{display:none}
#eqWin button{font-family:inherit;color:#20304B;cursor:pointer;background:none}
#eqWin .eq-wrap{box-sizing:border-box;height:100%;max-width:520px;margin:0 auto;display:flex;flex-direction:column;gap:6px;padding:6px 10px calc(8px + env(safe-area-inset-bottom))}
#eqWin .eq-pan{box-sizing:border-box;border-style:solid;border-color:transparent;border-width:6px 8px 11px;border-image:url(art/ui/k_panel_grey_a01.png) 24 28 32 fill / 6px 8px 11px stretch}
#eqWin .eq-lab{font-size:13px;font-weight:900;color:#4a5875;line-height:16px;margin:0 2px 3px}
#eqWin .eq-lab em{font-style:normal;color:#2a7fc9}
#eqWin .eq-head{flex:none;height:56px;display:flex;align-items:center;gap:8px}
#eqWin .eq-back{flex:none;width:64px;height:48px;padding:0;font-size:14px;font-weight:900;border-style:solid;border-color:transparent;border-width:4px 6px 8px;border-image:url(art/ui/k_panel_grey_a01.png) 24 28 32 fill / 4px 6px 8px stretch}
#eqWin .eq-head > img{width:44px;height:44px;border-radius:10px;object-fit:cover;object-position:50% 12%;background:#dbe6f3;box-shadow:0 2px 0 #20304B}
#eqWin .eq-ht b{display:block;font-size:20px;font-weight:900;line-height:24px;color:#fff;text-shadow:0 2px 0 #20304B}
#eqWin .eq-ht span{display:block;font-size:15px;font-weight:900;line-height:19px;color:#fff;text-shadow:0 2px 0 #20304B}
#eqWin .eqn-slots{flex:none;height:96px;padding:2px 2px 0}
#eqWin .eqn-slotrow{display:grid;grid-template-columns:repeat(4,1fr);gap:4px}
#eqWin .eqn-slot{height:58px;display:flex;flex-direction:column;align-items:center;justify-content:center;border-radius:10px;background:rgba(74,88,117,.08)}
#eqWin .eqn-slot.on{cursor:pointer;background:none;border-style:solid;border-color:transparent;border-width:3px 5px 7px;border-image:url(art/ui/k_panel_blue_a01.png) 24 28 32 fill / 3px 5px 7px stretch}
#eqWin .eqn-slot img{width:34px;height:34px;object-fit:contain}
#eqWin .eqn-slot b{font-size:11px;font-weight:900;line-height:13px;color:#fff;text-shadow:0 1px 0 #20304B;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:100%}
#eqWin .eqn-slot i,#eqWin .eqn-sub i{font-style:normal;font-size:12px;font-weight:800;color:#7a86a0}
#eqWin .eqn-subs{flex:none;height:68px;display:flex;align-items:center;gap:6px;padding:0 2px}
#eqWin .eqn-subrow{flex:1;display:grid;grid-template-columns:1fr 1fr;gap:4px;min-width:0}
#eqWin .eqn-sub{height:48px;display:flex;align-items:center;gap:4px;cursor:pointer;min-width:0}
#eqWin .eqn-sub img{width:36px;height:36px;object-fit:contain;flex:none}
#eqWin .eqn-sub b{font-size:12.5px;font-weight:900;line-height:15px;word-break:keep-all}
#eqWin .eq-rec{flex:none;height:48px;min-width:96px;padding:0 6px;font-size:13px;font-weight:900;line-height:15px;border-style:solid;border-color:transparent;border-width:4px 6px 8px;border-image:url(art/ui/k_panel_grey_a01.png) 24 28 32 fill / 4px 6px 8px stretch}
#eqWin .eq-tabs{flex:none;height:48px;display:grid;grid-template-columns:repeat(5,1fr);gap:3px}
#eqWin .eq-tab{height:48px;padding:0;font-size:13.5px;font-weight:900;border-style:solid;border-color:transparent;border-width:4px 6px 8px;border-image:url(art/ui/k_panel_grey_a01.png) 24 28 32 fill / 4px 6px 8px stretch}
#eqWin .eq-tab.sel{border-image-source:url(art/ui/k_panel_blue_a01.png);color:#fff;text-shadow:0 1px 0 #20304B}
#eqWin .eq-list{flex:1;min-height:0;overflow-y:auto;-webkit-overflow-scrolling:touch;padding:2px}
#eqWin .eqn-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:4px}
#eqWin .eq-cell{height:84px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;cursor:pointer;border-radius:10px;border-style:solid;border-color:transparent;border-width:3px 5px 7px}
#eqWin .eq-cell.sel{border-image:url(art/ui/k_panel_blue_a01.png) 24 28 32 fill / 3px 5px 7px stretch}
#eqWin .eq-cell img{width:44px;height:44px;object-fit:contain}
#eqWin .eq-cell b{font-size:12px;font-weight:900;line-height:14px;text-align:center;word-break:keep-all}
#eqWin .eq-cell.sel b{color:#fff;text-shadow:0 1px 0 #20304B}
#eqWin .eq-done{flex:none;height:60px;font-size:20px;font-weight:900;border-style:solid;border-color:transparent;border-width:5px 8px 11px;border-image:url(art/ui/k_panel_yellow_a01.png) 24 28 32 fill / 5px 8px 11px stretch}
#eqPop{position:absolute;inset:0;z-index:2;background:rgba(32,48,75,.45);display:flex;align-items:center;justify-content:center;padding:14px}
#eqPop.hidden{display:none}
#eqWin .eq-popbox{width:min(360px,100%);padding:6px;display:flex;flex-direction:column;gap:10px}
#eqWin .eq-poptop{display:flex;align-items:center;gap:10px}
#eqWin .eq-poptop img{width:84px;height:84px;object-fit:contain;flex:none}
#eqWin .eq-poptop b{display:block;font-size:20px;font-weight:900;line-height:24px}
#eqWin .eq-poptop span{display:block;font-size:13px;font-weight:900;color:#2a7fc9;line-height:17px}
#eqWin .eq-popdesc{font-size:15px;font-weight:800;line-height:22px;word-break:keep-all;padding:0 2px}
#eqWin .eq-popbtns{display:flex;gap:8px}
#eqWin .eq-btn-grey,#eqWin .eq-btn-blue{flex:1;height:56px;font-size:17px;font-weight:900;border-style:solid;border-color:transparent;border-width:5px 8px 11px;border-image:url(art/ui/k_panel_grey_a01.png) 24 28 32 fill / 5px 8px 11px stretch}
#eqWin .eq-btn-blue{border-image-source:url(art/ui/k_panel_blue_a01.png);color:#fff;text-shadow:0 1px 0 #20304B}
@media (orientation:landscape) and (max-height:560px){
  #eqWin .eq-wrap{max-width:900px;display:grid;grid-template-columns:40fr 60fr;grid-template-rows:auto auto auto 1fr;gap:5px 10px}
  #eqWin .eq-head{grid-column:1;grid-row:1;height:50px}
  #eqWin .eqn-slots{grid-column:1;grid-row:2}
  #eqWin .eqn-subs{grid-column:1;grid-row:3}
  #eqWin .eq-done{grid-column:1;grid-row:4;align-self:end;height:54px}
  #eqWin .eq-tabs{grid-column:2;grid-row:1}
  #eqWin .eq-list{grid-column:2;grid-row:2/5}
}
'''
i = s.index('</style>')
s = s[:i] + CSS + s[i:]
open(path, 'w', encoding='utf-8').write(s)
print('ok')
