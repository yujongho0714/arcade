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
      <div class="eq-pan eqn-subs"><div class="eqn-subcol"><div class="eq-lab">보조 능력 <em id="eqSubCount"></em></div><div class="eqn-subrow" id="eqSubs"></div></div><button class="eq-rec" id="eqRec">추천대로 끼우기</button></div>
      <div class="eq-tabs" id="eqTabs"></div>
      <div class="eq-pan eq-list"><div class="eqn-grid" id="eqGrid"></div></div>
      <button class="eq-done" id="eqDone">장착 완료</button>
    </div>
    <div id="eqSubPop" class="hidden">
      <div class="eq-pan eq-popbox">
        <div class="eq-poptop"><div><b>보조 능력 고르기</b><span>2개까지 끼울 수 있어요</span></div></div>
        <div class="eqn-subgrid" id="eqSubGrid"></div>
        <div class="eq-popbtns"><button class="eq-btn-grey" id="eqSubClose">닫기</button></div>
      </div>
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
      const DEF_IT = ['bubble', 'blackhole', 'document', 'reaper_bear'], DEF_SUB = ['double24', 'nullify50'];
      const defIt = !pickedItems.length, defSub = !pickedSubs.length;
      $('eqCount').textContent = defIt ? '비워 두면 아래 기본 4개가 들어가요' : `${pickedItems.length}/4`;
      $('eqSubCount').textContent = defSub ? '비워 두면 기본 2개' : `${pickedSubs.length}/2`;
      $('eqSlots').innerHTML = [0, 1, 2, 3].map(k => { const id = defIt ? DEF_IT[k] : pickedItems[k], it = MB.ITEMS[id];
        return it ? `<div class="eqn-slot ${defIt ? 'def' : 'on'}" data-eq-it="${id}"><img src="${it.img}" alt=""><b>${defIt ? '기본' : it.name}</b></div>` : `<div class="eqn-slot"><i>빈칸</i></div>`; }).join('');
      $('eqSubs').innerHTML = [0, 1].map(k => { const id = defSub ? DEF_SUB[k] : pickedSubs[k], o = MB.SUB_OPTS[id];
        return o ? `<div class="eqn-sub${defSub ? ' def' : ''}" data-eq-sublist="1"><img src="${o.img}" alt=""><b>${o.name}</b></div>` : `<div class="eqn-sub" data-eq-sublist="1"><i>빈칸</i></div>`; }).join('');
      $('eqSubGrid').innerHTML = Object.values(MB.SUB_OPTS).filter(o => MB.SUB_NEW[o.id]).map(o => `<div class="eq-cell${pickedSubs.includes(o.id) ? ' sel' : ''}" data-eq-sub="${o.id}"><img src="${o.img}" alt=""><b>${o.name}</b></div>`).join('');
      $('eqTabs').innerHTML = TABS.map(([k, t]) => `<button class="eq-tab${k === tab ? ' sel' : ''}" data-eq-tab="${k}">${t}</button>`).join('');
      $('eqGrid').innerHTML = Object.values(MB.ITEMS).filter(it => MB.ITEM_NEW[it.id] && (tab === 'all' || ITEM_CAT[it.id] === tab))
        .map(it => `<div class="eq-cell${pickedItems.includes(it.id) ? ' sel' : ''}" data-eq-it="${it.id}"><img src="${it.img}" alt=""><b>${it.name}</b></div>`).join('');
      document.querySelectorAll('#eqWin [data-eq-it]').forEach(e => e.onclick = () => eq.pop(e.dataset.eqIt, false));
      document.querySelectorAll('#eqWin [data-eq-sub]').forEach(e => e.onclick = () => eq.pop(e.dataset.eqSub, true));
      document.querySelectorAll('#eqWin [data-eq-sublist]').forEach(e => e.onclick = () => { MB.sfx('click'); $('eqSubPop').classList.remove('hidden'); });
      document.querySelectorAll('#eqWin [data-eq-tab]').forEach(e => e.onclick = () => { MB.sfx('click'); tab = e.dataset.eqTab; eq.render(); $('eqGrid').parentElement.scrollTop = 0; });
    };
    eq.pop = (id, sub) => {
      const o = sub ? MB.SUB_OPTS[id] : MB.ITEMS[id]; if (!o) return;
      MB.sfx('click'); popId = id; popSub = sub;
      $('eqPopImg').src = o.img; $('eqPopName').textContent = o.name; $('eqPopTag').textContent = sub ? '보조 능력' : (o.tag || '');
      $('eqPopDesc').textContent = o.desc;
      const on = (sub ? pickedSubs : pickedItems).includes(id), full = !sub && !on && pickedItems.length >= 4;
      const fullSub = sub && !on && pickedSubs.length >= 2, first = sub ? MB.SUB_OPTS[pickedSubs[0]] : MB.ITEMS[pickedItems[0]];
      $('eqPopAct').textContent = on ? '빼기' : ((full || fullSub) && first ? first.name + ' 빼고 끼우기' : '끼우기');
      $('eqPop').classList.remove('hidden');
    };
    $('eqPopAct').onclick = () => {
      const arr = popSub ? pickedSubs : pickedItems, max = popSub ? 2 : 4, i = arr.indexOf(popId);
      if (i >= 0) arr.splice(i, 1); else { if (arr.length >= max) arr.shift(); arr.push(popId); }
      MB.sfx('click'); $('eqPop').classList.add('hidden'); renderItems(); renderSubs(); renderDeckPreview(); eq.render();
    };
    $('eqSubClose').onclick = () => { MB.sfx('click'); $('eqSubPop').classList.add('hidden'); };
    $('eqSubPop').onclick = e => { if (e.target === $('eqSubPop')) $('eqSubPop').classList.add('hidden'); };
    $('eqPopClose').onclick = () => { MB.sfx('click'); $('eqPop').classList.add('hidden'); };
    $('eqPop').onclick = e => { if (e.target === $('eqPop')) $('eqPop').classList.add('hidden'); };
    $('eqRec').onclick = () => { const rec = CHAR_RECOMMEND[picked]; if (!rec) return;
      pickedItems.splice(0, pickedItems.length, ...rec.items); pickedSubs.splice(0, pickedSubs.length, ...rec.subs);
      MB.sfx('skill'); renderItems(); renderSubs(); renderDeckPreview(); eq.render(); };
    const hideAll = () => { ['eqPop', 'eqSubPop', 'eqWin'].forEach(k => $(k).classList.add('hidden')); };
    /* fromPop: 폰 뒤로 가기로 온 것(기록이 이미 빠짐). 화면 단추로 캐릭터 고르기로 갈 때는 끼우기 창 기록을 지움 */
    const dropMark = fromPop => { if (!fromPop && history.state && history.state.smc) { try { history.back(); } catch (e) {} } };
    const close = (done, fromPop) => { hideAll();
      if (MB._fromSm) { MB._fromSm = false; MB._fromBi = !!MB._smFromBi; openStartModal(); return; }
      if (MB._eqFrom === 'bi') { MB._eqFrom = null; if (done) { MB._fromBi = true; openStartModal(); } else { dropMark(fromPop); openBiWin(); } } };
    $('eqBack').onclick = () => { MB.sfx('click'); close(false); };
    $('eqDone').onclick = () => { MB.sfx('click'); close(true); };
    $('eqFace').onclick = () => { MB.sfx('click'); hideAll(); MB._fromSm = false; MB._eqFrom = null; dropMark(false); openBiWin(); };
    /* 폰 뒤로 가기: 작은 창 → 끼우기 창 순서로 닫기 */
    window.addEventListener('popstate', () => {
      if ($('eqWin').classList.contains('hidden')) return;
      const again = () => { try { history.pushState({ smc: 1 }, ''); } catch (e) {} };
      if (!$('eqPop').classList.contains('hidden')) { $('eqPop').classList.add('hidden'); again(); return; }
      if (!$('eqSubPop').classList.contains('hidden')) { $('eqSubPop').classList.add('hidden'); again(); return; }
      close(false, true);
    });
    MB.openEqWin = () => { if (!(history.state && history.state.smc)) { try { history.pushState({ smc: 1 }, ''); } catch (e) {} } ['charWin', 'itemWin', 'startModal', 'biWin'].forEach(k => { const e = $(k); if (e) e.classList.add('hidden'); });
      tab = 'all'; eq.render(); $('eqWin').classList.remove('hidden'); };
    MB.eqRender = eq.render;
    /* 아이템 규칙 캐릭터 능력 (실제 판정 숫자, GPT 검수 2026-12-21) */
    MB.ITEM_SKILLS = {
      katrina: [['관광지 대장', '관광지를 사면 그 통행료가 2배가 되고 홀짝 고르기가 한 번 늘어요(최대 5번). 이미 2배면 다시 늘지 않아요.'], ['두둑한 월급', '출발 칸을 지나면 월급을 1.5배 받아요.']],
      dennis: [['정확한 손', '주사위 조절이 92%로 시작하고 맞히는 범위가 1.32배 넓어요.'], ['설계비', '랜드마크를 완성하면 같은 줄에 있는 상대에게 통행료의 80%를 설계비로 받아요.']],
      rolland: [['땅 받기', '상대 땅에 서거나 상대를 만나면 75%로 상대의 가장 비싼 일반 땅을 받아요.'], ['빠른 랜드마크', '건물 3개를 지으면 85%로 랜드마크가 되고 통행료가 2·4·8배 중 하나로 올라요. 상대 도시는 15% 싸게 사고, 사면 75%로 바로 랜드마크예요.']],
      helen: [['더블 점프', '더블이 나오면 42%로 지금 줄의 원하는 칸으로 날아가요. 세 번째 더블이면 90%로 무인도에 안 가요.'], ['빈 땅 찾기', '내 땅에 서면 40%로 살 돈이 있는 빈 도시나 관광지로 가요. 독점이 위험할 땐 40%로 주사위를 한 번 더 굴려요.']],
      psyche: [['블록 쌓기', '건물 3개를 지으면 90%로 랜드마크가 되고, 82%로 앞뒤 4칸의 상대를 불러와요.'], ['폴짝 방울', '내 땅에 서면 통행료가 2배가 되고 52%로 같은 줄 어디든 뛰어가요. 내 랜드마크에 온 상대는 75%로 방울에 가둬요.']],
      mirage: [['블랙홀', '랜드마크를 짓거나 서면 85%로 빈 칸에 블랙홀을 열고 그 랜드마크 통행료가 2배가 돼요. 상대를 지나가거나 만나면 상대 돈의 25%(최소 30)를 가져와요(상대 돈이 40보다 많을 때).'], ['방울 가두기', '내 랜드마크나 블랙홀로 온 상대를 75%로 방울에 가두고 통행료를 30%(최소 30) 더 받아요.']],
      white_leonardo: [['뚝딱 공사', '건물을 지으면 85%로 지은 돈의 40%를 돌려받고 통행료가 2배가 돼요. 건물 3개면 85%로 랜드마크. 내 땅에 서면 50%로 같은 줄로 옮겨요.'], ['돌아가는 표지판', '상대를 지나가면 75%, 상대가 나를 지나가면 72%로 그 상대를 내 가장 비싼 랜드마크(통행료 4배)로 보내요. 천사카드는 70%로 무력화해요.']],
      watson: [['모서리 랜드마크', '모서리 칸에 서면 내 도시(팀전이면 우리 팀 도시) 하나를 골라 바로 랜드마크로 만들어요. 이미 랜드마크면 같은 줄 상대를 끌어와 85%로 방울에 가둬요.'], ['모서리 여행', '무인도에 가도 갇히지 않아요. 모서리에 서면 80%로 다른 모서리로 가요(한 번 굴릴 때 한 번).']],
    };
    MB.renderItemCharWin = pop => {
      const ch = MB.CHARS[picked]; if (!ch) return;
      $('biStrip').innerHTML = ruleChars().map(c => `<button class="bw-sl${c.id === picked ? ' on' : ''}" data-bi="${c.id}" aria-label="${c.name}"><img src="${c.img}" alt=""></button>`).join('');
      $('biStrip').querySelectorAll('[data-bi]').forEach(b => b.onclick = () => { picked = b.dataset.bi; try { localStorage.setItem('mb_pick_items', picked); } catch (e) {} MB.sfx('skill'); MB.renderItemCharWin(true); renderDeckPreview(); });
      const img = $('biHeroImg'); img.src = ch.img; img.alt = ch.name;
      if (pop) { img.classList.remove('pop'); void img.offsetWidth; img.classList.add('pop'); }
      $('biName').textContent = ch.name; $('biType').textContent = '아이템 규칙'; $('biType').style.background = ch.color; $('biCon').textContent = '능력 2개 + 아이템 4개';
      $('biGo').innerHTML = '아이템 끼우기<small>' + (pickedItems.length ? '고른 아이템 ' + pickedItems.length + '/4' : '기본 아이템 4개') + ' · ' + (pickedSubs.length ? '보조 능력 ' + pickedSubs.length + '/2' : '기본 보조 능력 2개') + '</small>';
      const sk = MB.ITEM_SKILLS[picked] || [];
      $('biList').innerHTML = sk.map((k, n) => `<div class="bw-ab" style="--c:${n ? '#3b82f6' : '#e5484d'}"><div style="flex:1;min-width:0"><div class="k">능력 ${n + 1}</div><div class="t">${k[0]}</div><div class="d">${k[1]}</div></div></div>`).join('');
      if (pop) $('biList').scrollTop = 0;
      const sec = document.querySelector('#biWin .bw-sec'); if (sec) sec.textContent = '끼운 아이템';
      $('biCommon').innerHTML = (pickedItems.length ? pickedItems : ['bubble', 'blackhole', 'document', 'reaper_bear']).map(id => MB.ITEMS[id] ? `<div class="bw-cm"><i><img src="${MB.ITEMS[id].img}" alt="" style="width:30px;height:30px;object-fit:contain"></i><b>${MB.ITEMS[id].name}</b></div>` : '').join('');
    };
  }
'''
rep("""  $('subPresetDef').onclick = () => {""", JS + """  $('subPresetDef').onclick = () => {""")
# #biWin: 아이템 규칙이면 아이템 규칙 캐릭터 화면으로
rep("""    const ch = MB.CHARS[picked];
    if (!ch || !ch.builtin) return;
    $('biStrip').innerHTML""", """    const ch = MB.CHARS[picked];
    if (ch && !ch.builtin && MB.ITEM_RULE_OPEN && MB.renderItemCharWin) { MB.renderItemCharWin(pop); return; }
    if (!ch || !ch.builtin) return;
    { const sec = document.querySelector('#biWin .bw-sec'); if (sec) sec.textContent = '기본 능력'; }
    $('biStrip').innerHTML""")
rep("""  $('biGo').onclick = () => { MB._fromBi = true; $('biWin').classList.add('hidden'); openStartModal(); };""",
    """  $('biGo').onclick = () => { if (selectedRule !== 'builtin' && MB.ITEM_RULE_OPEN && MB.openEqWin) { MB._eqFrom = 'bi'; MB._fromSm = false; $('biWin').classList.add('hidden'); MB.openEqWin(); return; } MB._fromBi = true; $('biWin').classList.add('hidden'); openStartModal(); };""")
rep("""if (back && selectedRule === 'builtin') openBiWin();""", """if (back && (selectedRule === 'builtin' || MB.ITEM_RULE_OPEN)) openBiWin();""")
# 옛 캐릭터 창(#charWin)은 쓰지 않음: 어느 규칙이든 캐릭터 고르기 화면으로
rep("""    if (selectedRule === 'builtin') { fixPickedForRule(); openBiWin(); return; }
    $('itemWin').classList.add('hidden');""", """    if (selectedRule === 'builtin' || MB.ITEM_RULE_OPEN) { fixPickedForRule(); openBiWin(); return; }
    $('itemWin').classList.add('hidden');""")
rep("""  MB.homeScreen = () => { if (selectedRule === 'builtin') { fixPickedForRule(); openBiWin(); } };""",
    """  MB.homeScreen = () => { if (selectedRule === 'builtin' || MB.ITEM_RULE_OPEN) { fixPickedForRule(); openBiWin(); } };""")
rep("""        : pickedItems.slice(0, 4).map(id => MB.ITEMS[id] ? `<div class="smc-ab"><span class="smc-it">${MB.itemSvg(id, 34)}</span><b>${MB.ITEMS[id].name}</b></div>` : '').join('');""",
    """        : (pickedItems.length ? pickedItems : ['bubble', 'blackhole', 'document', 'reaper_bear']).slice(0, 4).map(id => MB.ITEMS[id] ? `<div class="smc-ab${pickedItems.length ? '' : ' def'}"><span class="smc-it">${MB.itemSvg(id, 34)}</span><b>${MB.ITEMS[id].name}</b></div>` : '').join('');
      if (!bi && !pickedItems.length) $('smcAbilLab').textContent = '기본 아이템 4개';""")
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
#eqWin .eq-head > img{width:48px;height:48px;cursor:pointer;border-radius:10px;object-fit:cover;object-position:50% 12%;background:#dbe6f3;box-shadow:0 2px 0 #20304B}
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
#eqWin .eqn-subcol{flex:1;min-width:0}
#smC .smc-ab.def{opacity:.55}
#eqWin .eqn-subs{height:88px!important}
#eqWin .eqn-slot.def,#eqWin .eqn-sub.def{opacity:.55}
#eqWin .eqn-slot.def b{color:#4a5875;text-shadow:none}
#eqSubPop{position:absolute;inset:0;z-index:2;background:rgba(32,48,75,.45);display:flex;align-items:center;justify-content:center;padding:14px}
#eqSubPop.hidden{display:none}
#eqWin .eqn-subgrid{display:grid;grid-template-columns:repeat(3,1fr);gap:4px}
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
