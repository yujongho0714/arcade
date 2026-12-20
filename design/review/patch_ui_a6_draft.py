"""모두의마블 설정 창(#startModal) 정리 (patch_ui_a5 뒤) - 2026-12-20
GPT 5줄 기획 → 시안 A·B → GPT 사전검수 → 종호 님 선택 → 구현.
- 위: 고른 캐릭터 얼굴·이름·'게임 설정' / 가운데만 스크롤 / 아래 '돌아가기'·'게임 시작' 54px 고정 / 가로 2열
- Kenney 판(CC0): 파랑=고름, 회색=안 고름, 노랑=시작. 이모지·금테·발광 없음
- 지우지 않음: 미리보기(맵 극장), 아이템 규칙의 행템 변경·추천 장착, '전원 시작 지급' 칸(숨김만)
사용: python3 -I patch_ui_a6.py marble/index.html [A|B]
"""
import sys
path = sys.argv[1]; VAR = (sys.argv[2] if len(sys.argv) > 2 else 'A').upper()
s = open(path, encoding='utf-8').read()


def rep(a, b, count=1):
    global s
    n = s.count(a)
    assert n == count, (n, a[:120])
    s = s.replace(a, b)

# 1) 제목 → 얼굴·이름·게임 설정, 가운데 스크롤 시작
rep("""    <div class="nm-start-box">
      <h2>🎲 게임 시작 설정 (맵 & 대결 인원 선택)</h2>
""", """    <div class="nm-start-box">
      <div class="sm-head"><img id="smFace" src="" alt=""><div><b id="smName"></b><span>게임 설정</span></div></div>
      <div class="sm-scroll">
""")
# 규칙 칸: 문구
rep("""        <div style="font-size:13px;font-weight:900;color:#fde047;margin-bottom:6px;">규칙</div>""",
    """        <div class="sm-lab">규칙</div>""")
rep("""            <small>아이템 없이 캐릭터마다 능력 4개 (공격·인수·건설·이동)</small>""", """            <small>캐릭터마다 능력 4개</small>""")
rep("""            <small>기존 방식 · 행운아이템 4칸 + 보조능력</small>""", """            <small>아이템을 골라 끼워요</small>""")
# 판
rep("""        <div style="font-size:13px;font-weight:900;color:#fde047;margin-bottom:6px;">1️⃣ 어떤 맵으로 플레이할까요?</div>""",
    """        <div class="sm-lab">판 고르기</div>""")
rep("""            <b>✋ 신의 손 맵</b>
            <small>특수 칸 도착 시 보드 타일을 들어 올려 길을 막거나(블록 상승), 내 도시를 무료 증축하는 클래식 전략 맵!</small>
            <button class="nm-map-demo-btn" data-mapdemo="god">🎬 맵 미리보기</button>""",
    """            <b>신의 손</b>
            <small>특수 칸에 서면 길을 막거나 내 도시를 공짜로 키워요</small>
            <button class="nm-map-demo-btn" data-mapdemo="god">미리보기</button>""")
rep("""            <b>🌊 수상도시 맵</b>
            <small>워터펌프로 라인 시작점에서 내가 고른 칸까지 물줄기를 흘려보내세요! 물줄기 위에 선 상대는 도착 칸까지 휩쓸려 가고, 다른 사람이 펌프로 끌 때까지 계속 흘러요!</small>
            <button class="nm-map-demo-btn" data-mapdemo="water">🎬 맵 미리보기</button>""",
    """            <b>수상도시</b>
            <small>물줄기를 흘려 상대를 쓸어 보내요</small>
            <button class="nm-map-demo-btn" data-mapdemo="water">미리보기</button>""")
# 인원
rep("""        <div style="font-size:13px;font-weight:900;color:#fde047;margin-bottom:6px;">2️⃣ 몇 명이서 대결할까요?</div>""",
    """        <div class="sm-lab">몇 명이서 할까요?</div>""")
for a, b in [("""<b>1:1 대결</b>
            <small>2인 진검승부</small>""", """<b>1대1</b>
            <small>개인전</small>"""), ("""<b>3인 개인전</b>
            <small>3인 난전</small>""", """<b>3명</b>
            <small>개인전</small>"""), ("""<b>4인 개인전</b>
            <small>4인 풀파티</small>""", """<b>4명</b>
            <small>개인전</small>"""), ("""<b>2:2 팀전</b>
            <small>블루 vs 레드</small>""", """<b>2대2</b>
            <small>팀전</small>""")]:
    rep(a, b)
# 컴퓨터
rep("""        <div style="font-size:13px;font-weight:900;color:#fde047;margin-bottom:6px;">🤖 AI 난이도 (7단계 · 캐릭터·행운아이템 자동 장착)</div>""",
    """        <div class="sm-lab">컴퓨터 실력</div>""")
# 순서: 판 → 인원 → 컴퓨터 → 규칙 → (지급 안내 숨김) → (아이템 규칙일 때 장착 줄)
i0 = s.index('      <div>\n        <div class="sm-lab">규칙</div>')
i1 = s.index('      <div>\n        <div class="sm-lab">판 고르기</div>')
ruleBlock = s[i0:i1]
s = s[:i0] + s[i1:]
j = s.index('      <!-- 3️⃣ 시작 아이템 구매')
s = s[:j] + ruleBlock + s[j:]
# 지급 안내 칸·장착 줄에 표시용 클래스
rep("""      <div style="background:linear-gradient(180deg,#2e1065,#1e1b4b);border:2.5px solid #ffd24a;""", """      <div class="sm-give" style="background:linear-gradient(180deg,#2e1065,#1e1b4b);border:2.5px solid #ffd24a;""")
rep("""      <div style="background:rgba(0,0,0,.38);border:2px solid #c89646;border-radius:14px;padding:10px 12px;display:flex;flex-direction:column;gap:8px;">""",
    """      <div class="sm-deck" style="background:rgba(0,0,0,.38);border:2px solid #c89646;border-radius:14px;padding:10px 12px;display:flex;flex-direction:column;gap:8px;">""")
rep("""            출전 캐릭터: <b id="smCharName" style="color:#fde047;">왓슨</b> · 장착 행운아이템 (<span id="smItemCount">4/4</span>)""",
    """            <b id="smCharName" style="display:none">왓슨</b>장착 아이템 (<span id="smItemCount">4/4</span>)""")
rep(""">⭐ 추천행템 자동장착</button>""", """>추천 아이템 끼우기</button>""")
rep(""">🍀 행템 변경</button>""", """>아이템 바꾸기</button>""")
# 아래 단추: 스크롤 닫고 고정 줄, 돌아가기 왼쪽
rep("""      <div style="display:flex;gap:10px;margin-top:4px;">
        <button id="startBtn" class="nm-start-big-btn" style="height:56px;font-size:22px;flex:2;">🎲 지금 바로 대결 시작!</button>
        <button id="cancelStartModalBtn" style="flex:1;border-radius:14px;background:#475569;color:#fff;font-size:16px;font-weight:900;border:2px solid #94a3b8;">돌아가기</button>
      </div>""", """      </div>
      <div class="sm-foot">
        <button id="cancelStartModalBtn">돌아가기</button>
        <button id="startBtn" class="nm-start-big-btn">게임 시작</button>
      </div>""")

# 2) JS
rep("""    $('startBtn').textContent = `🎲 ${ch.name}(으)로 ${mapName} (${modeName}) 시작!`;""",
    """    $('startBtn').textContent = '게임 시작';
    if ($('smFace')) { $('smFace').src = ch.img; $('smName').textContent = ch.name; }""")
rep("""    $('ruleBar').querySelectorAll('[data-rule]').forEach(x => x.classList.toggle('sel', x.dataset.rule === selectedRule));
    const B = MB.BUILTIN;""", """    $('ruleBar').querySelectorAll('[data-rule]').forEach(x => x.classList.toggle('sel', x.dataset.rule === selectedRule));
    document.querySelector('#startModal .nm-start-box').classList.toggle('rule-items', selectedRule !== 'builtin');
    renderAiBar();
    const B = MB.BUILTIN;""")
# 규칙 설명: 쉬운 말 + 숫자 같이
k0 = s.index("    $('ruleDesc').innerHTML = selectedRule === 'builtin'")
k1 = s.index("\n  }", k0)
s = s[:k0] + """    { const P = x => Math.round(x * 100), F = x => x >= 0.9 ? '항상' : x >= 0.65 ? '자주' : x >= 0.45 ? '반반' : '가끔';
      const cell = (n, v) => `<div><b>${n}</b><span>${v}</span></div>`;
      $('ruleDesc').innerHTML = selectedRule === 'builtin'
        ? `<em>모두 가진 기본 능력</em>` + cell('주사위 조절', `나 ${P(B.diceHuman.HIT)}% · 컴퓨터 ${P(B.diceAI)}%`) + cell('무인도 탈출', `${F(B.island)} (${P(B.island)}%)`) + cell('공격 막기', `${F(B.nullify)} (${P(B.nullify)}%)`) + cell('천사카드 무력화', `${F(B.tear)} (${P(B.tear)}%)`)
        : '<em>아이템 4칸과 보조 능력 2칸을 직접 골라 끼워요</em>'; }"""+ s[k1:]
rep("""      d.innerHTML = `<b style="font-size:13px;">${al.icon} ${al.name}</b><small>Lv.${al.id}</small>`;""",
    """      d.innerHTML = `<b style="font-size:13px;">${al.name}</b><small>${al.id}단계</small>`;""")
rep("""    if ($('aiLvDesc')) $('aiLvDesc').innerHTML = `<b style="color:#fde047;">${cur.icon} ${cur.name}</b> — ${cur.desc}`;""",
    """    const KID = [null, '실수를 아주 많이 해요.', '가끔 크게 실수해요.', '독점을 자주 놓쳐요.', '처음이라면 보통으로 해 보세요.', '실수가 적고 독점을 잘 막아요.', '거의 실수하지 않아요.', '실수하지 않아요. 가장 어려워요.'];
    if ($('aiLvDesc')) $('aiLvDesc').textContent = `${cur.id}단계 · ${cur.name} — ` + (selectedRule === 'builtin' ? KID[cur.id] : cur.desc);""")

# 3) 고른 판 설명 한 줄 (판 칸 안 설명은 숨기고 줄 아래에)
rep("""        <div class="nm-map-cards" id="mapBar">""", """        <div class="nm-map-cards" id="mapBar">""")
i = s.index('<div class="nm-map-cards" id="mapBar">'); j = s.index('\n      </div>', s.index('data-map="water"'))
s = s[:j] + '\n        <div id="smMapDesc"></div>' + s[j:]
rep("""    $('startBtn').textContent = '게임 시작';""", """    $('startBtn').textContent = '게임 시작';
    if ($('smMapDesc')) $('smMapDesc').textContent = selectedMap === 'water' ? '수상도시 — 물줄기로 상대를 밀어내요.' : '신의 손 — 길을 막거나 내 건물을 공짜로 키워요.';""")
# 4) 설정 창에서 '아이템 바꾸기'로 갔다가 닫으면 설정 창으로 돌아오기
rep("""  $('smChangeItemBtn').onclick = () => openItemWin('item');""", """  $('smChangeItemBtn').onclick = () => { MB._fromSm = true; openItemWin('item'); };
  ['closeItemWinBtn', 'homeFromItemBtn'].forEach(id => { const e = $(id); if (e) e.addEventListener('click', () => { if (MB._fromSm) { MB._fromSm = false; openStartModal(); } }); });""")

CSS = r'''/* ===== [설정 창 수정 B안] (2026-12-20, GPT 사전검수 반영) Kenney UI Pack CC0 ===== */
#startModal{background:url(art/a/sky_a01.webp) center/cover #8fc8ef!important;padding:0!important;display:flex;align-items:stretch;justify-content:center;backdrop-filter:none!important;height:100dvh}
#startModal.hidden{display:none!important}
#startModal .nm-start-box{all:unset;box-sizing:border-box;display:flex!important;flex-direction:column;width:100%;max-width:560px;height:100%;min-height:0;font-family:"Pretendard","Noto Sans KR","Noto Sans CJK KR",sans-serif;color:#22304f}
#startModal .sm-head{flex:none;display:flex;align-items:center;gap:10px;padding:8px 12px 4px}
#startModal .sm-head img{width:48px;height:48px;object-fit:cover;object-position:50% 12%;box-sizing:border-box;border-style:solid;border-color:transparent;border-width:4px 5px 7px;border-image:url(art/ui/k_panel_grey_a01.png) 24 28 32 fill / 4px 5px 7px stretch}
#startModal .sm-head b{display:block;font-size:20px;font-weight:900;color:#fff;text-shadow:0 2px 0 #20304b;line-height:1.15}
#startModal .sm-head span{font-size:13px;font-weight:900;color:#fff;text-shadow:0 2px 0 #20304b}
#startModal .sm-scroll{flex:1;min-height:0;overflow-y:auto;-webkit-overflow-scrolling:touch;padding:2px 12px 10px;display:flex;flex-direction:column;gap:8px}
#startModal .sm-scroll > div{background:none!important;border:0!important;box-shadow:none!important;padding:0!important;border-radius:0!important}
#startModal .sm-lab{font-size:14px;font-weight:900;color:#fff;text-shadow:0 2px 0 #20304b;margin-bottom:5px}
#startModal .sm-give{display:none!important}
#startModal .nm-start-box:not(.rule-items) .sm-deck{display:none!important}
#mapBar,#modeBar,#ruleBar,#aiLvBar{display:grid!important;gap:6px!important;background:none!important;border:0!important;border-radius:0!important;padding:0!important;box-shadow:none!important}
#startModal #mapBar{grid-template-columns:1fr 1fr!important}
#startModal #modeBar{grid-template-columns:repeat(4,1fr)!important}
#startModal #ruleBar{grid-template-columns:1fr 1fr!important}
#startModal #aiLvBar{grid-template-columns:repeat(4,1fr)!important}
#startModal .nm-map-card,#startModal .nm-mode-card{all:unset;box-sizing:border-box;position:relative;min-height:48px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;cursor:pointer;
  border-style:solid;border-color:transparent;border-width:6px 8px 10px;border-image:url(art/ui/k_panel_grey_a01.png) 24 28 32 fill / 6px 8px 10px stretch;color:#22304f}
#startModal .nm-map-card.sel,#startModal .nm-mode-card.sel{border-image-source:url(art/ui/k_panel_blue_a01.png);color:#fff}
#startModal .nm-map-card b,#startModal .nm-mode-card b{display:block;font-size:15px!important;font-weight:900;color:inherit!important;line-height:1.2;margin:0}
#startModal .nm-map-card.sel b,#startModal .nm-mode-card.sel b{text-shadow:0 1px 0 #20304b}
#startModal .nm-mode-card small{display:block;font-size:11.5px;font-weight:800;opacity:.85;color:inherit!important;margin:0}
#startModal .nm-map-card{flex-direction:row;justify-content:space-between;gap:6px;padding:0 0 0 4px;min-height:58px}
#startModal .nm-map-card small{display:none}
#startModal .nm-map-demo-btn{all:unset;box-sizing:border-box;flex:none;height:48px;min-width:72px;display:flex;align-items:center;justify-content:center;padding:0 6px;font-size:13px;font-weight:900;color:#22304f;cursor:pointer;
  border-style:solid;border-color:transparent;border-width:5px 7px 9px;border-image:url(art/ui/k_panel_grey_a01.png) 24 28 32 fill / 5px 7px 9px stretch}
#smMapDesc,#aiLvDesc{grid-column:1/-1;margin-top:4px!important;background:none!important;padding:0 2px!important;border-radius:0!important;font-size:13px!important;line-height:18px!important;font-weight:800;color:#22304f!important}
#startModal #aiLvBar .nm-mode-card{min-height:48px}
#startModal #aiLvBar .nm-mode-card b{font-size:14px!important}
#startModal #aiLvBar .nm-mode-card small{font-size:10.5px}
#ruleDesc{margin-top:6px!important;padding:6px 10px 9px!important;border-radius:0!important;background:transparent!important;display:grid;grid-template-columns:1fr 1fr;gap:2px 10px;
  border-style:solid;border-color:transparent;border-width:6px 8px 10px;border-image:url(art/ui/k_panel_grey_a01.png) 24 28 32 fill / 6px 8px 10px stretch;color:#22304f!important}
#ruleDesc em{grid-column:1/-1;font-style:normal;font-size:12px;font-weight:900;color:#4c5a78}
#ruleDesc div{display:flex;flex-direction:column;line-height:18px}
#ruleDesc b{font-size:13px;font-weight:900;color:#22304f}
#ruleDesc span{font-size:12.5px;font-weight:800;color:#4c5a78}
#startModal .sm-deck{color:#22304f!important;border-style:solid!important;border-color:transparent!important;border-width:6px 8px 10px!important;border-image:url(art/ui/k_panel_grey_a01.png) 24 28 32 fill / 6px 8px 10px stretch!important;padding:6px 8px!important}
#startModal .sm-deck .nm-qbtn{min-height:44px}
#startModal .sm-foot{flex:none;display:flex;gap:8px;padding:8px 12px calc(10px + env(safe-area-inset-bottom));background:rgba(34,48,79,.35)}
#cancelStartModalBtn,#startBtn{all:unset;box-sizing:border-box;height:54px!important;display:flex;align-items:center;justify-content:center;font-weight:900;cursor:pointer;
  border-style:solid!important;border-color:transparent!important;border-width:7px 9px 12px!important;border-radius:0!important;box-shadow:none!important;text-shadow:none!important;animation:none!important}
#cancelStartModalBtn{flex:1;font-size:16px;color:#22304f!important;background:transparent!important;border-image:url(art/ui/k_panel_grey_a01.png) 24 28 32 fill / 7px 9px 12px stretch!important}
#startBtn{flex:2;font-size:20px;color:#4a3200!important;background:transparent!important;border-image:url(art/ui/k_panel_yellow_a01.png) 24 28 32 fill / 7px 9px 12px stretch!important}
@media (max-width:339px){
  #startModal .nm-map-card{flex-direction:column;align-items:stretch;padding:2px 0 0;gap:2px}
  #startModal .nm-map-card b{text-align:center}
  #startModal .nm-map-demo-btn{min-width:0}
}
@media (orientation:landscape) and (max-height:560px){
  #startModal .nm-start-box{max-width:none}
  #startModal .sm-head{padding:4px 12px 0}
  #startModal .sm-scroll{display:grid;grid-template-columns:1fr 1fr;column-gap:14px;align-content:start}
  #startModal #aiLvBar{grid-template-columns:repeat(7,1fr)!important}
  #startModal #aiLvBar .nm-mode-card small{display:none}
  #startModal #aiLvBar{gap:4px!important}
  #startModal #aiLvBar .nm-mode-card{border-width:5px 4px 9px!important}
  #startModal #aiLvBar .nm-mode-card b{font-size:13px!important;white-space:nowrap;letter-spacing:-.3px}
  #startModal .sm-foot{padding:6px 12px calc(6px + env(safe-area-inset-bottom))}
}
'''
rep("""</style>
</head>""", CSS + """</style>
</head>""")
open(path, 'w', encoding='utf-8').write(s)
print('ok', VAR)
