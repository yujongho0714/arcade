"""모두의마블 캐릭터 고르기 첫 화면 (patch_ui_a4 뒤) - 2026-12-20
종호 님 17:26 "캐릭도 고르게 해줘야하는데 고르는 것도 없고" → GPT 시안 사전검수 → 수정 A안 "이대로 만들기 (GPT 추천)".
- 캐릭터 능력 규칙(기본)이면 들어오자마자 캐릭터 창(#biWin)을 첫 화면으로: 8명 4열×2행, 고른 캐릭터·능력 4개(판 하나에)·기본 능력·'○○로 시작'
- 하늘 배경 + Kenney 판(CC0), 금테·발광·이모지 없음. 그림은 원래 캐릭터·능력 그림
- 지우지 않음: 예전 큰 캐릭터 시작 화면(#select)은 '뒤로'로 감, 아이템 규칙이면 예전 화면 그대로, ?auto= 시험 주소는 바로 시작
- GPT 위험 목록: 시작하면 #biWin 도 닫기, 설정 취소하면 들어온 화면으로, 설정에서 아이템 규칙으로 바꾸면 예전 화면으로, 로비로 돌아오면 다시 이 화면
"""
import sys
path = sys.argv[1]
s = open(path, encoding='utf-8').read()


def rep(a, b, count=1):
    global s
    n = s.count(a)
    assert n == count, (n, a[:100])
    s = s.replace(a, b)


CSS = r'''/* ===== [캐릭터 고르기 수정 A안] 첫 화면 (2026-12-20 종호 님 선택, GPT 사전검수 규격) ===== */
/* 캐릭터 고르기 시안 공통: 하늘 배경 + Kenney 판 (CC0) */
#biWin{background:#8fc8ef!important;color:#22304f!important}
#biWin .bw-bg{background:url(art/a/sky_a01.webp) center/cover!important;filter:none!important}
#biWin .bw-vign{display:none!important}
#biWin .bw-wrap{gap:8px!important;padding:8px 10px calc(10px + env(safe-area-inset-bottom))!important}
#biWin .bw-top{height:48px;gap:8px!important}
#biWin .bw-back{width:auto!important;min-width:64px;height:44px!important;border-radius:0!important;box-shadow:none!important;background:transparent!important;border-style:solid!important;border-color:transparent!important;border-width:6px 8px 9px!important;border-image:url(art/ui/k_panel_grey_a01.png) 24 28 32 fill / 6px 8px 9px stretch!important;font-size:14px;font-weight:900;color:#22304f}
#biWin .bw-ttl{flex:1;white-space:nowrap;font-size:19px!important;color:#fff!important;text-shadow:0 2px 0 #20304b,0 0 2px #20304b!important}
#biWin .bw-set{height:44px;padding:0 10px;font-size:13px;font-weight:900;color:#fff;text-shadow:0 1px 0 #20304b;border-style:solid;border-color:transparent;border-width:6px 8px 9px;border-image:url(art/ui/k_panel_blue_a01.png) 24 28 32 fill / 6px 8px 9px stretch;display:flex;align-items:center;white-space:nowrap}
#biWin .bw-strip{display:grid!important;grid-template-columns:repeat(4,minmax(0,1fr));gap:6px!important;overflow:visible!important;padding:0!important}
#biWin .bw-sl{width:auto!important;height:var(--slh)!important;border-radius:0!important;background:transparent!important;box-shadow:none!important;overflow:visible!important;
  border-style:solid!important;border-color:transparent!important;border-width:6px 7px 9px!important;border-image:url(art/ui/k_panel_grey_a01.png) 24 28 32 fill / 6px 7px 9px stretch!important}
#biWin .bw-sl.on{border-image-source:url(art/ui/k_panel_blue_a01.png)!important}
#biWin .bw-sl img{position:absolute!important;left:50%!important;top:-2px!important;width:var(--fc)!important;height:var(--fc)!important;transform:translateX(-50%);object-fit:cover;object-position:50% 12%;background:#fff;border-radius:8px}
#biWin .bw-sl::after{content:attr(aria-label);position:absolute;left:0;right:0;bottom:-3px;line-height:14px;text-align:center;font-size:12px;font-weight:900;color:#22304f}
#biWin .bw-sl.on::after{color:#fff;text-shadow:0 1px 0 #20304b}
#biWin .bw-hero{height:var(--hh)!important;border-style:solid;border-color:transparent;border-width:10px 12px 14px;border-image:url(art/ui/k_panel_grey_a01.png) 24 28 32 fill / 10px 12px 14px stretch}
#biWin .bw-hero img{filter:drop-shadow(0 4px 4px rgba(0,0,0,.25))!important;max-width:44%!important}
#biWin .bw-info{width:54%!important;text-align:left!important;top:2px!important}
#biWin .bw-plate{background:none!important;border:0!important;box-shadow:none!important;padding:0!important;color:#22304f!important;font-size:22px!important}
#biWin .bw-type{border-radius:0!important;color:#fff!important;font-size:12px!important;padding:1px 7px!important;margin-top:2px!important;margin-left:8px;vertical-align:4px}
#biWin .bw-info br{display:none}
#biWin .bw-con{color:#4c5a78!important;font-size:13.5px!important;margin-top:6px!important}
#biWin .bw-list{gap:6px!important}
#biWin .bw-ab{background:transparent!important;border-radius:0!important;box-shadow:none!important;padding:2px 4px!important;
  border-style:solid!important;border-color:transparent!important;border-width:6px 8px 9px!important;border-image:url(art/ui/k_panel_grey_a01.png) 24 28 32 fill / 6px 8px 9px stretch!important}
#biWin .bw-ab img{width:var(--ai)!important;height:var(--ai)!important;border-radius:8px}
#biWin .bw-ab .t{color:#22304f!important;font-size:15px!important}
#biWin .bw-ab .d{color:#4c5a78!important;font-size:13px!important;line-height:1.35!important}
#biWin .bw-ab .k{color:#fff!important;background:var(--c);display:inline-block;padding:0 5px;font-size:11px!important}
#biWin .bw-fq{background:none!important;box-shadow:none!important;color:#22304f!important;font-size:13px!important;padding:0 2px!important}
#biWin .bw-common{gap:6px!important}
#biWin .bw-common::before{content:'모두가 가진 능력';position:absolute;left:0;top:-17px;font-size:12px;font-weight:900;color:#fff;text-shadow:0 1px 0 #20304b}
#biWin .bw-common{position:relative;margin-top:16px}
#biWin .bw-cm{background:transparent!important;border-radius:0!important;border-style:solid!important;border-color:transparent!important;border-width:5px 6px 8px!important;border-image:url(art/ui/k_panel_grey_a01.png) 24 28 32 fill / 5px 6px 8px stretch!important;padding:0!important}
#biWin .bw-cm i{color:#4c5a78!important}
#biWin .bw-cm b{color:#22304f!important}
#biWin .bw-go{border-radius:0!important;box-shadow:none!important;background:transparent!important;height:var(--goh)!important;min-height:var(--goh);font-size:19px!important;font-weight:900!important;color:#4a3200!important;text-shadow:none!important;
  border-style:solid!important;border-color:transparent!important;border-width:8px 10px 13px!important;border-image:url(art/ui/k_panel_yellow_a01.png) 24 28 32 fill / 8px 10px 13px stretch!important}
#biWin .bw-go small{display:block;font-size:11.5px;font-weight:800;color:#6b4a00}
/* 수정 A안 (GPT 사전검수 규격) */
#biWin{--slh:68px;--fc:40px;--hh:116px;--ai:40px;--goh:56px}
#biWin .bw-wrap{gap:6px!important}
#biWin .bw-top{height:48px}
#biWin .bw-back,#biWin .bw-set{height:48px!important}
#biWin .bw-ttl{font-size:18px!important;text-shadow:0 2px 0 #20304b!important}
#biWin .bw-sl img{background:none!important;border-radius:0!important}
#biWin .bw-hero{flex:none}
#biWin .bw-type{background:none!important;color:#4c5a78!important;font-size:13px!important;padding:0!important;margin-left:6px}
/* 능력 4개를 판 하나에 */
#biWin .bw-list{flex:1;min-height:0;overflow-y:auto;gap:0!important;border-style:solid;border-color:transparent;border-width:10px 12px 14px;border-image:url(art/ui/k_panel_grey_a01.png) 24 28 32 fill / 10px 12px 14px stretch}
#biWin .bw-ab{border:0!important;border-image:none!important;padding:5px 0!important;border-bottom:1px solid rgba(34,48,79,.12)!important}
#biWin .bw-ab:last-child{border-bottom:0!important}
#biWin .bw-ab .k{background:none!important;color:var(--c)!important;padding:0!important;font-size:13px!important;display:inline!important;margin-right:6px}
#biWin .bw-ab .t{display:inline!important}
#biWin .bw-ab img{box-shadow:0 0 0 2px var(--c)}
#biWin .bw-sec{flex:none;font-size:13px;font-weight:900;color:#fff;text-shadow:0 1px 0 #20304b;margin-bottom:-2px}
#biWin .bw-common{margin-top:0!important}
#biWin .bw-common::before{display:none!important}
#biWin .bw-cm{min-height:48px;display:flex;flex-direction:column;justify-content:center}
#biWin .bw-cm i{font-size:11.5px!important;line-height:1.2;word-break:keep-all}
#biWin .bw-go{flex:none}
#biWin .bw-go small{font-size:12px!important}
@media (orientation:portrait) and (max-height:700px){
  #biWin{--slh:60px;--fc:36px;--hh:82px;--ai:36px;--goh:52px}
  #biWin .bw-wrap{gap:5px!important}
  #biWin .bw-ttl{font-size:16px!important}
  #biWin .bw-ab .t{font-size:14px!important}
  #biWin .bw-con{font-size:13px!important;margin-top:2px!important}
  #biWin .bw-plate{font-size:19px!important}
}

#biWin .bw-ttl .t-s{display:none}
@media (max-width:379px),(orientation:portrait) and (max-height:700px){#biWin .bw-ttl .t-l{display:none}#biWin .bw-ttl .t-s{display:inline}}
#biWin .bw-set{cursor:pointer;border-radius:0;background:transparent}
#biWin .bw-back{padding:0 8px!important}
@media (orientation:landscape) and (max-height:560px){
  #biWin .bw-sec{display:none}
  #biWin .bw-con{display:block!important;font-size:12.5px!important}
  #biWin .bw-ttl .t-l{display:none}#biWin .bw-ttl .t-s{display:inline}
  #biWin{--slh:58px;--fc:34px;--goh:58px}
}
'''

# 1) 위 줄: 뒤로(글자) · 제목 · 설정 / 기본 능력 제목
rep("""        <button class="bw-back" id="biWinBack" aria-label="돌아가기"><svg viewBox="0 0 24 24" width="24" height="24"><path d="M15 5l-7 7 7 7" stroke="#5a3305" stroke-width="3.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg></button>
        <div class="bw-ttl">캐릭터</div>""",
    """        <button class="bw-back" id="biWinBack" aria-label="돌아가기">뒤로</button>
        <div class="bw-ttl"><span class="t-l">캐릭터를 골라요</span><span class="t-s">캐릭터 선택</span></div>
        <button class="bw-set" id="biSet">설정</button>""")
rep("""      <div class="bw-common" id="biCommon"></div>""", """      <div class="bw-sec">기본 능력</div>
      <div class="bw-common" id="biCommon"></div>""")

# 2) 그리기: 짧은 소개, 시작 단추 글자(이름+으로/로 + 지금 설정), 천사카드 무력화, 캐릭터 바꾸면 능력 목록 맨 위로
rep("""    $('biCon').textContent = ch.role || '';""", """    const SH = { bi_moru: '처음 하는 친구에게 추천해요', bi_neon: '상대를 내 땅으로 끌어와요', bi_lupin: '상대 땅을 사들여 한 줄을 채워요', bi_tongtong: '내 땅을 밟고 이리저리 뛰어요', bi_monggeul: '들어온 상대를 방울에 가둬요', bi_nova: '길목에 블랙홀을 열어요', bi_ttukttak: '랜드마크를 빨리 지어요', bi_haram: '먼 곳으로 날아가 역전해요' };
    $('biCon').textContent = SH[picked] || ch.role || '';
    { const last = ch.name.slice(-1).charCodeAt(0), ro = (last >= 0xAC00 && last <= 0xD7A3 && (last - 0xAC00) % 28 && (last - 0xAC00) % 28 !== 8) ? '으로' : '로';
      const mapN = selectedMap === 'water' ? '수상도시' : '신의 손', modeN = { '1v1': '1대1', '3p': '3명', '4p': '4명', '2v2': '2대2 팀' }[selectedMode] || '1대1';
      $('biGo').innerHTML = `${ch.name}${ro} 시작<small>${mapN} · ${modeN} · 컴퓨터 ${MB.AI_LEVELS[selectedAiLv] ? MB.AI_LEVELS[selectedAiLv].name : ''}</small>`; }
    if (pop) $('biList').scrollTop = 0;""")
rep("""    $('biCommon').innerHTML = [['주사위 조절', B.diceHuman.HIT], ['무인도 탈출', B.island], ['공격 막기', B.nullify], ['천사 무력화', B.tear]]""",
    """    $('biCommon').innerHTML = [['주사위 조절', B.diceHuman.HIT], ['무인도 탈출', B.island], ['공격 막기', B.nullify], ['천사카드 무력화', B.tear]]""")

# 3) 설정 단추, 시작 단추: 어디서 왔는지 기억 → 설정 취소하면 이 화면으로
rep("""  $('biGo').onclick = () => { $('biWin').classList.add('hidden'); openStartModal(); };""",
    """  $('biGo').onclick = () => { MB._fromBi = true; $('biWin').classList.add('hidden'); openStartModal(); };
  $('biSet').onclick = () => { MB._fromBi = true; $('biWin').classList.add('hidden'); openStartModal(); };
  $('biWinBack').addEventListener('click', () => { MB._fromBi = false; });
  /* 첫 화면·로비로 돌아올 때: 캐릭터 능력 규칙이면 캐릭터 고르기 화면 */
  MB.homeScreen = () => { if (selectedRule === 'builtin') { fixPickedForRule(); openBiWin(); } };""")
rep("""  $('cancelStartModalBtn').onclick = () => { MB.sfx('click'); $('startModal').classList.add('hidden'); };""",
    """  $('cancelStartModalBtn').onclick = () => { MB.sfx('click'); $('startModal').classList.add('hidden'); if (MB._fromBi && selectedRule === 'builtin') openBiWin(); };""")

# 4) 시작하면 모든 고르기 창 닫기
rep("""    $('select').classList.add('gone'); $('hud').classList.remove('hidden'); document.body.classList.remove('myRoll');""",
    """    $('select').classList.add('gone'); $('hud').classList.remove('hidden'); document.body.classList.remove('myRoll');
    ['biWin', 'charWin', 'itemWin', 'startModal'].forEach(id => { const e = $(id); if (e) e.classList.add('hidden'); }); MB._fromBi = false;""")

# 5) 로비로 돌아오면 다시 첫 화면
rep("""          if ($('startModal')) $('startModal').classList.add('hidden');
          $('select').classList.remove('gone');
        };""", """          if ($('startModal')) $('startModal').classList.add('hidden');
          $('select').classList.remove('gone');
          if (MB.homeScreen) MB.homeScreen();
        };""")

# 6) 처음 들어오면 (시험 주소 ?auto= 가 아니면) 캐릭터 고르기 화면
rep("""  if (params.get('auto')) start(params.get('auto'), params.get('mode') || '1v1', pickedItems);""",
    """  if (params.get('auto')) start(params.get('auto'), params.get('mode') || '1v1', pickedItems);
  else if (MB.homeScreen) MB.homeScreen();""")

# 7) CSS (맨 뒤)
rep("""</style>
</head>""", CSS + """</style>
</head>""")

# ---------- GPT 결과검수(d8e35ed) 반영 ----------
# 규칙을 바꿨다 돌아와도 고른 캐릭터를 규칙별로 기억
rep("""  const fixPickedForRule = () => { if (!ruleChars().some(c => c.id === picked)) picked = ruleChars()[0].id; };""",
    """  const fixPickedForRule = () => {
    if (ruleChars().some(c => c.id === picked)) { try { localStorage.setItem('mb_pick_' + selectedRule, picked); } catch (e) {} return; }
    let last = null; try { last = localStorage.getItem('mb_pick_' + selectedRule); } catch (e) {}
    picked = (last && ruleChars().some(c => c.id === last)) ? last : ruleChars()[0].id;
  };""")
rep("""    $('biStrip').querySelectorAll('[data-bi]').forEach(b => b.onclick = () => { picked = b.dataset.bi; MB.sfx('skill'); renderBiWin(true); renderDeckPreview(); });""",
    """    $('biStrip').querySelectorAll('[data-bi]').forEach(b => b.onclick = () => { picked = b.dataset.bi; try { localStorage.setItem('mb_pick_builtin', picked); } catch (e) {} MB.sfx('skill'); renderBiWin(true); renderDeckPreview(); });""")
# 설정 창 닫기: 돌아갈 곳을 읽고 바로 지움, 글자 '돌아가기'
rep("""  $('cancelStartModalBtn').onclick = () => { MB.sfx('click'); $('startModal').classList.add('hidden'); if (MB._fromBi && selectedRule === 'builtin') openBiWin(); };""",
    """  $('cancelStartModalBtn').onclick = () => { MB.sfx('click'); $('startModal').classList.add('hidden'); const back = MB._fromBi; MB._fromBi = false; if (back && selectedRule === 'builtin') openBiWin(); };""")
rep(""">취소</button>""", """>돌아가기</button>""")
# 능력이 아래에 더 있으면 알려 주기
rep("""    if (pop) $('biList').scrollTop = 0;""", """    if (pop) $('biList').scrollTop = 0;
    { const L = $('biList'), upd = () => L.classList.toggle('more', L.scrollHeight - L.scrollTop - L.clientHeight > 6);
      L.onscroll = upd; requestAnimationFrame(upd); }""")
# 루핀 황금 열쇠 설명 (GPT 문구)
rep("""['황금 열쇠', '같은 줄 친구 땅을 억지로 사요 (친구 땅은 늘 싸게 사요)', '가끔']""",
    """['황금 열쇠', '같은 줄의 상대 땅을 살 수 있어요. 살 때는 늘 할인돼요', '가끔']""")
rep("""</style>
</head>""", """#biWin .bw-list{position:relative}
#biWin .bw-list.more::after{content:'아래로 밀면 능력이 더 있어요';position:sticky;display:block;bottom:-2px;margin-top:-22px;height:22px;line-height:22px;text-align:center;font-size:12px;font-weight:900;color:#fff;background:rgba(34,48,79,.78)}
#biWin .bw-go{display:flex!important;flex-direction:column;align-items:center;justify-content:center;font-size:19px!important;line-height:22px!important;padding-top:0!important;padding-bottom:0!important}
#biWin .bw-go small{font-size:12px!important;line-height:16px!important}
#biWin .bw-common{border-style:solid!important;border-color:transparent!important;border-width:6px 8px 10px!important;border-image:url(art/ui/k_panel_grey_a01.png) 24 28 32 fill / 6px 8px 10px stretch!important;gap:0!important}
#biWin .bw-cm{border:0!important;border-image:none!important;min-height:44px}
#biWin .bw-cm + .bw-cm{border-left:1px solid rgba(34,48,79,.14)!important}
</style>
</head>""")

open(path, 'w', encoding='utf-8').write(s)
print('ok')
