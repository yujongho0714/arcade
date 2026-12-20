"""모두의마블 설정 창 시안 C '대전 준비' (patch_ui_a6_block 뒤) - 2026-12-20
GPT 재기획(채팅 'UI 기획 검수 보고서', 568b770) → 종호 님 "좋아, 그걸로 시안 만들어".
- 그림으로 고르기: 판 썸네일 2장, 인원 말 그림 4개, 로봇·능력 그림 (marble/art/setup, 제미나이)
- 지금 값만 보이고, 컴퓨터 실력은 '바꾸기'를 누르면 작은 창에서 7단계 고름
- 하늘은 배경만, 내용은 Kenney 밝은 판(CC0) 위. 고른 것만 파랑, 시작 노랑. 이모지·금테·발광 없음
- 원래 설정 창(.nm-start-box)은 지우지 않고 숨김. 새 화면의 단추는 원래 단추를 눌러 주기만 함(게임 규칙·저장 그대로)
- 2대2 그림(ic_p2v2_a01)이 아직 없으면 4명 그림으로 대신 보임(onerror)
사용: python3 -I patch_ui_a7_setup.py marble/index.html
"""
import sys
path = sys.argv[1]
s = open(path, encoding='utf-8').read()
assert 'id="smC"' not in s, 'already patched'


def rep(a, b, count=1):
    global s
    n = s.count(a)
    assert n == count, (n, a[:120])
    s = s.replace(a, b)

HTML = '''
    <div id="smC">
      <div class="smc-wrap">
        <div class="smc-head">
          <img id="smcFace" src="" alt="">
          <div class="smc-ht"><b>대전 준비</b><span id="smcName"></span></div>
        </div>
        <div class="smc-left">
          <div class="smc-pan smc-maps">
            <div class="smc-lab">판</div>
            <div class="smc-maprow">
              <div class="smc-map" data-smc-map="god"><img class="smc-mapimg" src="art/setup/map_god_a01.webp" alt=""><b>신의 손</b><button class="smc-look" data-smc-look="god" aria-label="신의 손 미리보기"><img src="art/setup/ic_preview_a01.webp" alt=""></button></div>
              <div class="smc-map" data-smc-map="water"><img class="smc-mapimg" src="art/setup/map_water_a01.webp" alt=""><b>수상도시</b><button class="smc-look" data-smc-look="water" aria-label="수상도시 미리보기"><img src="art/setup/ic_preview_a01.webp" alt=""></button></div>
            </div>
          </div>
          <div class="smc-pan smc-abil" id="smcAbil">
            <div class="smc-lab smc-abtop"><span id="smcAbilLab">능력</span><em>자세히 보기</em></div>
            <div class="smc-abrow" id="smcAbRow"></div>
          </div>
        </div>
        <div class="smc-right">
          <div class="smc-pan smc-modes">
            <div class="smc-lab">대전 방식</div>
            <div class="smc-moderow">
              <div class="smc-mode" data-smc-mode="1v1"><img src="art/setup/ic_p1v1_a01.webp" alt=""><b>1대1</b></div>
              <div class="smc-mode" data-smc-mode="3p"><img src="art/setup/ic_p3_a01.webp" alt=""><b>3명</b></div>
              <div class="smc-mode" data-smc-mode="4p"><img src="art/setup/ic_p4_a01.webp" alt=""><b>4명</b></div>
              <div class="smc-mode" data-smc-mode="2v2"><img src="art/setup/ic_p2v2_a01.webp" onerror="this.onerror=null;this.src='art/setup/ic_p4_a01.webp'" alt=""><b>2대2</b></div>
            </div>
          </div>
          <div class="smc-pan smc-line">
            <img src="art/setup/ic_robot_a01.webp" alt="">
            <div class="smc-lt"><i>컴퓨터 실력</i><b id="smcAi"></b></div>
            <button class="smc-chg" id="smcAiChg">바꾸기</button>
          </div>
          <div class="smc-pan smc-line" id="smcRuleLine">
            <img id="smcRuleImg" src="art/setup/ic_ability_a01.webp" alt="">
            <div class="smc-lt"><i>규칙</i><b id="smcRule"></b></div>
            <button class="smc-chg" id="smcRuleChg">바꾸기</button>
          </div>
        </div>
        <div class="smc-foot">
          <button class="smc-back" id="smcBack">돌아가기</button>
          <button class="smc-go" id="smcGo">게임 시작</button>
        </div>
      </div>
      <div id="smcAiWin" class="hidden">
        <div class="smc-pan smc-aibox">
          <div class="smc-aitop"><img src="art/setup/ic_robot_a01.webp" alt=""><b>컴퓨터 실력</b></div>
          <div class="smc-aigrid" id="smcAiGrid"></div>
          <div class="smc-aidesc" id="smcAiDesc"></div>
          <button class="smc-back smc-aiok" id="smcAiOk">닫기</button>
        </div>
      </div>
    </div>
'''
rep('''  <div id="startModal" class="hidden">
    <div class="nm-start-box">''', '''  <div id="startModal" class="hidden">''' + HTML + '''    <div class="nm-start-box">''')

JS = r'''
  /* ===== 설정 창 시안 C '대전 준비' (patch_ui_a7_setup) — 원래 단추를 눌러 주고, 보이는 값만 새로 그림 ===== */
  {
    const KID = [null, '실수를 아주 많이 해요.', '가끔 크게 실수해요.', '독점을 자주 놓쳐요.', '처음이라면 보통으로 해 보세요.', '실수가 적고 독점을 잘 막아요.', '거의 실수하지 않아요.', '실수하지 않아요. 가장 어려워요.'];
    const smc = {};
    const ensureAiBar = () => { if (!$('aiLvBar').children.length) renderAiBar(); };
    smc.render = () => {
      if (!$('smC')) return;
      const ch = MB.CHARS[picked] || MB.CHARS.bi_moru;
      $('smcFace').src = ch.img; $('smcName').textContent = ch.name;
      document.querySelectorAll('#smC [data-smc-map]').forEach(e => e.classList.toggle('sel', e.dataset.smcMap === selectedMap));
      document.querySelectorAll('#smC [data-smc-mode]').forEach(e => e.classList.toggle('sel', e.dataset.smcMode === selectedMode));
      const al = MB.AI_LEVELS[selectedAiLv] || MB.AI_LEVELS[4];
      $('smcAi').textContent = `${al.name} · ${al.id}단계`;
      const bi = selectedRule === 'builtin';
      $('smcRule').textContent = bi ? '캐릭터 능력' : '아이템 장착';
      $('smcRuleImg').src = bi ? 'art/setup/ic_ability_a01.webp' : 'art/setup/ic_items_a01.webp';
      $('smcRuleChg').style.display = MB.ITEM_RULE_OPEN ? '' : 'none';
      $('smcRuleLine').style.display = MB.ITEM_RULE_OPEN ? '' : 'none';
      $('smcAbilLab').textContent = bi ? `${ch.name}의 능력` : '장착 아이템';
      $('smcAbRow').innerHTML = bi && ch.icons
        ? (ch.skills4 || []).map((k, n) => `<div class="smc-ab" style="--c:${MB.BI_SLOTS[n][1]}"><img src="${ch.icons[n]}" alt=""><b>${k[0]}</b></div>`).join('')
        : pickedItems.slice(0, 4).map(id => MB.ITEMS[id] ? `<div class="smc-ab"><span class="smc-it">${MB.itemSvg(id, 34)}</span><b>${MB.ITEMS[id].name}</b></div>` : '').join('');
      if (!$('smcAiWin').classList.contains('hidden')) smc.renderAi();
    };
    smc.renderAi = () => {
      $('smcAiGrid').innerHTML = MB.AI_LEVELS.slice(1).map(a => `<button class="smc-lv${a.id === selectedAiLv ? ' sel' : ''}" data-smc-lv="${a.id}"><b>${a.name}</b><small>${a.id}단계</small></button>`).join('');
      const al = MB.AI_LEVELS[selectedAiLv];
      $('smcAiDesc').textContent = `${al.id}단계 ${al.name} — ${selectedRule === 'builtin' ? KID[al.id] : al.desc}`;
      $('smcAiGrid').querySelectorAll('[data-smc-lv]').forEach(b => b.onclick = () => {
        const id = +b.dataset.smcLv; if (!MB.AI_LEVELS[id]) return;
        selectedAiLv = id; MB.sfx('click');
        try { localStorage.setItem('mb_ai_level', String(id)); } catch (e) {}
        renderAiBar(); renderDeckPreview(); smc.render(); smc.renderAi();
      });
    };
    document.querySelectorAll('#smC [data-smc-map]').forEach(e => e.onclick = () => { const t = $('mapBar').querySelector(`[data-map="${e.dataset.smcMap}"]`); if (t) t.click(); smc.render(); });
    document.querySelectorAll('#smC [data-smc-mode]').forEach(e => e.onclick = () => { const t = $('modeBar').querySelector(`[data-mode="${e.dataset.smcMode}"]`); if (t) t.click(); smc.render(); });
    document.querySelectorAll('#smC [data-smc-look]').forEach(b => b.onclick = ev => { ev.stopPropagation(); MB.sfx('click'); MB._smLook = { bi: MB._fromBi };
      Promise.resolve(MB.openMapTheater(b.dataset.smcLook)).then(() => { if (MB._smLook && !document.getElementById('demo3dBar')) { const k = MB._smLook; MB._smLook = null; MB._fromBi = k.bi; openStartModal(); } }); });
    /* 판 미리보기를 닫으면 설정 창으로 돌아오기 (원래는 예전 첫 화면으로 갔음) */
    document.addEventListener('click', e => { if (MB._smLook && e.target.closest && e.target.closest('#d3Close')) { const k = MB._smLook; MB._smLook = null; setTimeout(() => { MB._fromBi = k.bi; openStartModal(); }, 0); } }, true);
    $('smcAiChg').onclick = () => { MB.sfx('click'); ensureAiBar(); $('smcAiWin').classList.remove('hidden'); smc.renderAi(); };
    $('smcAiOk').onclick = () => { MB.sfx('click'); $('smcAiWin').classList.add('hidden'); };
    $('smcAiWin').onclick = e => { if (e.target === $('smcAiWin')) $('smcAiWin').classList.add('hidden'); };
    $('smcRuleChg').onclick = () => { if (!MB.ITEM_RULE_OPEN) return; const t = $('ruleBar').querySelector(`[data-rule="${selectedRule === 'builtin' ? 'items' : 'builtin'}"]`); if (t) t.click(); smc.render(); };
    $('smcAbil').onclick = () => { MB._smFromBi = MB._fromBi; if (selectedRule === 'builtin') { MB._fromSm = true; openBiWin(); } else if (MB.ITEM_RULE_OPEN) { MB._fromSm = true; openItemWin('item'); } };
    $('smcBack').onclick = () => { const viaUi = !!(history.state && history.state.smc); $('smcAiWin').classList.add('hidden'); $('cancelStartModalBtn').click(); if (viaUi) { try { history.back(); } catch (e) {} } };
    $('smcGo').onclick = () => { $('smcAiWin').classList.add('hidden'); $('startBtn').click(); };
    /* 능력 보기·아이템 창에서 '뒤로' 누르면 설정 창으로 돌아오기 */
    ['biWinBack', 'closeItemWinBtn', 'homeFromItemBtn'].forEach(id => { const e = $(id); if (e) e.addEventListener('click', () => { if (MB._fromSm) { MB._fromSm = false; MB._fromBi = !!MB._smFromBi; openStartModal(); } }); });
    $('biGo').addEventListener('click', () => { MB._fromSm = false; });
    $('biSet').addEventListener('click', () => { MB._fromSm = false; });
    new MutationObserver(() => { if (!$('startModal').classList.contains('hidden')) smc.render(); else $('smcAiWin').classList.add('hidden'); })
      .observe($('startModal'), { attributes: true, attributeFilter: ['class'] });
    /* 폰 뒤로 가기: 설정 창이 열려 있으면 작은 창 닫기 → 설정 창 닫기(돌아가기와 같음) */
    new MutationObserver(() => { if (!$('startModal').classList.contains('hidden') && !(history.state && history.state.smc)) { try { history.pushState({ smc: 1 }, ''); } catch (e) {} } })
      .observe($('startModal'), { attributes: true, attributeFilter: ['class'] });
    window.addEventListener('popstate', () => {
      /* 설정 창에서 연 판 미리보기·캐릭터 능력 창에서 뒤로 가기 → 설정 창으로 */
      if (MB._smLook && document.getElementById('demo3dBar')) { const c = document.querySelector('#demo3dBar #d3Close'); if (c) c.click(); return; }
      if (MB._fromSm && !$('biWin').classList.contains('hidden')) { $('biWinBack').click(); return; }
      if (MB._fromSm && $('itemWin') && !$('itemWin').classList.contains('hidden')) { $('closeItemWinBtn').click(); return; }
      if ($('startModal').classList.contains('hidden')) return;
      if (!$('smcAiWin').classList.contains('hidden')) { $('smcAiWin').classList.add('hidden'); try { history.pushState({ smc: 1 }, ''); } catch (e) {} return; }
      $('smcBack').click();
    });
    MB.smcRender = smc.render;
  }
'''
rep("""  $('smChangeItemBtn').onclick = () => openItemWin('item');
""", """  $('smChangeItemBtn').onclick = () => openItemWin('item');
""" + JS)

CSS = r'''
/* ===== [설정 창 시안 C '대전 준비'] (2026-12-20, GPT 재기획) 그림: marble/art/setup(제미나이), 판: Kenney UI Pack CC0 ===== */
#startModal{background:url(art/a/sky_a01.webp) center/cover #8fc8ef!important;backdrop-filter:none!important;padding:0!important;display:block!important;height:100dvh}
#startModal.hidden{display:none!important}
#startModal > .nm-start-box{display:none!important}
#smC{position:absolute;inset:0;font-family:"Pretendard","Noto Sans KR","Noto Sans CJK KR",sans-serif;color:#20304B}
#smC button{font-family:inherit}
#smC .smc-wrap{box-sizing:border-box;height:100%;max-width:520px;margin:0 auto;display:flex;flex-direction:column;gap:7px;padding:8px 10px calc(8px + env(safe-area-inset-bottom))}
#smC .smc-left,#smC .smc-right{display:contents}
#smC .smc-head{order:0}#smC .smc-maps{order:1}#smC .smc-modes{order:2}#smC .smc-line{order:3}#smC .smc-abil{order:4}#smC .smc-foot{order:5}
#smC .smc-pan{box-sizing:border-box;border-style:solid;border-color:transparent;border-width:6px 8px 11px;border-image:url(art/ui/k_panel_grey_a01.png) 24 28 32 fill / 6px 8px 11px stretch}
#smC .smc-lab{font-size:13px;font-weight:900;line-height:16px;color:#4a5875;margin:0 2px 3px}
#smC .smc-head{flex:none;display:flex;align-items:center;gap:10px;height:56px;padding:0 4px}
#smC .smc-head img{width:46px;height:46px;object-fit:cover;object-position:50% 12%;border-radius:10px;background:#dbe6f3;box-shadow:0 2px 0 #20304B}
#smC .smc-ht b{display:block;font-size:20px;font-weight:900;line-height:24px;color:#fff;text-shadow:0 2px 0 #20304B}
#smC .smc-ht span{display:block;font-size:15px;font-weight:900;line-height:19px;color:#fff;text-shadow:0 2px 0 #20304B}
#smC .smc-maps{flex:1 1 174px;min-height:140px;display:flex;flex-direction:column;padding:2px 2px 0}
#smC .smc-maprow{flex:1;min-height:0;display:grid;grid-template-columns:1fr 1fr;gap:6px}
#smC .smc-map{position:relative;min-height:0;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;cursor:pointer;border-radius:10px;padding:0 0 4px;
  border-style:solid;border-color:transparent;border-width:4px 6px 8px;border-image:none}
#smC .smc-map.sel{border-image:url(art/ui/k_panel_blue_a01.png) 24 28 32 fill / 4px 6px 8px stretch}
#smC .smc-mapimg{flex:1;min-height:0;width:100%;object-fit:contain;pointer-events:none}
#smC .smc-map b{font-size:16px;font-weight:900;line-height:20px}
#smC .smc-map.sel b{color:#fff;text-shadow:0 1px 0 #20304B}
#smC .smc-look{position:absolute;top:-2px;right:-2px;width:48px;height:48px;padding:0;border:0;background:none;cursor:pointer}
#smC .smc-look img{width:30px;height:30px;object-fit:contain;filter:drop-shadow(0 2px 1px rgba(32,48,75,.35))}
#smC .smc-modes{flex:none;height:104px;padding:2px 2px 0}
#smC .smc-moderow{display:grid;grid-template-columns:repeat(4,1fr);gap:4px}
#smC .smc-mode{height:72px;display:flex;flex-direction:column;align-items:center;justify-content:center;cursor:pointer;border-radius:10px;
  border-style:solid;border-color:transparent;border-width:4px 6px 8px}
#smC .smc-mode.sel{border-image:url(art/ui/k_panel_blue_a01.png) 24 28 32 fill / 4px 6px 8px stretch}
#smC .smc-mode img{height:40px;width:56px;object-fit:contain;pointer-events:none}
#smC .smc-mode b{font-size:15px;font-weight:900;line-height:18px}
#smC .smc-mode.sel b{color:#fff;text-shadow:0 1px 0 #20304B}
#smC .smc-line{flex:none;height:68px;display:flex;align-items:center;gap:8px;padding:0 2px 0 4px}
#smC .smc-line > img{width:50px;height:46px;object-fit:contain;flex:none}
#smC .smc-lt{flex:1;min-width:0}
#smC .smc-lt i{display:block;font-style:normal;font-size:13px;font-weight:800;color:#4a5875;line-height:16px}
#smC .smc-lt b{display:block;font-size:16px;font-weight:900;line-height:21px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#smC .smc-chg{flex:none;height:48px;min-width:76px;padding:0 6px;font-size:14px;font-weight:900;color:#20304B;cursor:pointer;background:none;
  border-style:solid;border-color:transparent;border-width:4px 6px 8px;border-image:url(art/ui/k_panel_grey_a01.png) 24 28 32 fill / 4px 6px 8px stretch;filter:drop-shadow(0 1px 0 rgba(32,48,75,.25))}
#smC .smc-abil{flex:none;height:112px;padding:2px 2px 0;cursor:pointer;display:flex;flex-direction:column;justify-content:flex-start}
#smC .smc-abtop{display:flex;justify-content:space-between;align-items:baseline}
#smC .smc-abtop em{font-style:normal;font-size:13px;font-weight:900;color:#2a7fc9}
#smC .smc-abil .smc-lab{margin-bottom:1px}
#smC .smc-abrow{display:grid;grid-template-columns:repeat(4,1fr);gap:4px;margin:auto 0}
#smC .smc-ab{display:flex;flex-direction:column;align-items:center;gap:3px;min-width:0}
#smC .smc-ab img,#smC .smc-ab .smc-it{width:36px;height:36px;flex:none;object-fit:contain;display:grid;place-items:center}
#smC .smc-ab b{font-size:13px;font-weight:900;line-height:16px;text-align:center;word-break:keep-all;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:100%}
#smC .smc-foot{flex:none;display:flex;gap:8px;height:60px}
#smC .smc-back,#smC .smc-go{height:60px;padding:0;font-size:17px;font-weight:900;color:#20304B;cursor:pointer;background:none;
  border-style:solid;border-color:transparent;border-width:5px 8px 11px;border-image:url(art/ui/k_panel_grey_a01.png) 24 28 32 fill / 5px 8px 11px stretch}
#smC .smc-back{flex:1}
#smC .smc-go{flex:2;font-size:21px;border-image-source:url(art/ui/k_panel_yellow_a01.png)}
#smcAiWin{position:absolute;inset:0;z-index:2;background:rgba(32,48,75,.45);display:flex;align-items:center;justify-content:center;padding:12px}
#smcAiWin.hidden{display:none}
#smC .smc-aibox{width:min(360px,100%);padding:6px 6px 4px;display:flex;flex-direction:column;gap:8px}
#smC .smc-aitop{display:flex;align-items:center;gap:8px}
#smC .smc-aitop img{width:44px;height:40px;object-fit:contain}
#smC .smc-aitop b{font-size:19px;font-weight:900}
#smC .smc-aigrid{display:grid;grid-template-columns:repeat(4,1fr);gap:4px}
#smC .smc-lv{height:56px;padding:0;cursor:pointer;background:none;color:#20304B;display:flex;flex-direction:column;align-items:center;justify-content:center;
  border-style:solid;border-color:transparent;border-width:4px 6px 8px;border-image:url(art/ui/k_panel_grey_a01.png) 24 28 32 fill / 4px 6px 8px stretch}
#smC .smc-lv.sel{border-image-source:url(art/ui/k_panel_blue_a01.png);color:#fff;text-shadow:0 1px 0 #20304B}
#smC .smc-lv b{font-size:15px;font-weight:900;line-height:18px}
#smC .smc-lv small{font-size:12px;font-weight:800;line-height:14px}
#smC .smc-aidesc{font-size:14px;font-weight:800;line-height:19px;min-height:38px;padding:0 4px;word-break:keep-all}
#smC .smc-aiok{flex:none;width:100%;height:56px}
/* 작은 폰 */
@media (max-height:600px) and (orientation:portrait){
  #smC .smc-wrap{gap:5px;padding-top:4px}
  #smC .smc-head{height:52px}#smC .smc-head img{width:38px;height:38px}
  #smC .smc-mode{height:62px}#smC .smc-mode img{height:32px}
  #smC .smc-line{height:60px}#smC .smc-abil{height:92px}#smC .smc-modes{height:94px}
  #smC .smc-foot,#smC .smc-back,#smC .smc-go{height:56px}
}
@media (max-width:340px){#smC .smc-mode b{font-size:13px}#smC .smc-chg{min-width:64px;font-size:13px}#smC .smc-ab b{font-size:12px}}
/* 가로: 왼쪽 45% 판·캐릭터, 오른쪽 55% 나머지 */
@media (orientation:landscape) and (max-height:560px){
  #smC .smc-wrap{max-width:900px;display:grid;grid-template-columns:45fr 55fr;grid-template-rows:auto 1fr auto;gap:6px 10px;padding:6px 12px calc(6px + env(safe-area-inset-bottom))}
  #smC .smc-head{grid-column:1/-1;height:52px;justify-self:start;width:45%}
  #smC .smc-left,#smC .smc-right{display:flex;flex-direction:column;gap:6px;min-height:0}
  #smC .smc-maps{flex:1 1 auto;min-height:0}
  #smC .smc-mode{height:62px}#smC .smc-mode img{height:32px}
  #smC .smc-line{height:60px}#smC .smc-abil{height:88px}#smC .smc-modes{height:96px}
  #smC .smc-foot{grid-column:1/-1;height:54px}#smC .smc-back,#smC .smc-go{height:54px}
  #smC .smc-foot .smc-back{flex:0 0 calc(45% - 5px)}
}
'''
# 판 미리보기 단추 글자 이모지 빼기 (GPT 검수 2026-12-21, 9768행 근처)
rep(">🐢 0.5x</button>\n        <button id=\"d3Replay\" style=\"flex:1.4;background:#d97706;color:#fff;border-radius:8px;padding:7px;font-weight:900;\">🔄 다시보기</button>\n        <button id=\"d3Close\" style=\"flex:1;background:#ef4444;color:#fff;border-radius:8px;padding:7px;font-weight:900;\">✕ 닫기</button>",
    ">0.5배 빠르기</button>\n        <button id=\"d3Replay\" style=\"flex:1.4;background:#d97706;color:#fff;border-radius:8px;padding:7px;font-weight:900;\">다시 보기</button>\n        <button id=\"d3Close\" style=\"flex:1;background:#ef4444;color:#fff;border-radius:8px;padding:7px;font-weight:900;\">닫기</button>", 2)
rep("e.target.textContent = view.speed <= 0.5 ? '🐢 0.5x' : '▶️ 1x';", "e.target.textContent = view.speed <= 0.5 ? '0.5배 빠르기' : '1배 빠르기';", 2)
rep("setTxt('✅ 시연 완료!', '[🔄 다시보기]로 언제든 다시 볼 수 있어요.');", "setTxt('미리보기 끝', '다시 보기를 누르면 처음부터 볼 수 있어요.');")
i = s.index('</style>')
s = s[:i] + CSS + s[i:]
open(path, 'w', encoding='utf-8').write(s)
print('ok')
