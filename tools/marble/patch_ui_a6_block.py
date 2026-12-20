"""옛 캐릭터(진짜 모두의마블 캐릭터) 막기 (patch_ui_a5 뒤) - 2026-12-20 23:3x
종호 님 23:14 "왓슨은 쓰면안되지 않나? 저건 진짜 모두의마블캐릭터잖아" → GPT 추천: 아이템 규칙을 오리지널 8명으로 바꾸기 전까지 임시로 닫기.
- MB.ITEM_RULE_OPEN=false 이면: 저장된 'items' 규칙도 '캐릭터 능력'으로, 설정 창 '아이템 장착' 단추 숨김, start()에 옛 캐릭터가 오면 모루로
- 지우지 않음: 아이템 규칙 코드·옛 캐릭터 데이터는 그대로(나중에 오리지널 8명으로 바꿀 때 씀). 되살리기: ITEM_RULE_OPEN=true
"""
import sys
path = sys.argv[1]
s = open(path, encoding='utf-8').read()
def rep(a, b, count=1):
    global s
    n = s.count(a); assert n == count, (n, a[:100]); s = s.replace(a, b)
rep("""  let selectedRule = 'builtin';
  try { const r = localStorage.getItem('mb_rule'); if (r === 'builtin' || r === 'items') selectedRule = r; } catch (e) {}""",
"""  let selectedRule = 'builtin';
  MB.ITEM_RULE_OPEN = false; /* 아이템 규칙은 옛 캐릭터(진짜 모두의마블 캐릭터)를 써서 닫아 둠 (2026-12-20 종호 님). 오리지널 8명으로 바꾼 뒤 true */
  try { const r = localStorage.getItem('mb_rule'); if (r === 'builtin' || (r === 'items' && MB.ITEM_RULE_OPEN)) selectedRule = r; } catch (e) {}""")
rep("""      <!-- 출전 캐릭터 & 추천행템 원클릭 점검 -->
      <div style="background:rgba(0,0,0,.38);""", """      <!-- 출전 캐릭터 & 추천행템 원클릭 점검 -->
      <div class="sm-deck" style="background:rgba(0,0,0,.38);""")
# GPT 결과검수: 닫힘 표시는 플래그를 따라감
rep("""  $('ruleBar').querySelectorAll('[data-rule]').forEach(bt => {""", """  if (!MB.ITEM_RULE_OPEN) { document.body.classList.add('itemRuleClosed'); }
  $('ruleBar').querySelectorAll('[data-rule]').forEach(bt => {""")
# 판 미리보기 상대: 닫혀 있으면 오리지널 캐릭터만
rep("""    const myId = picked, oppId = Object.keys(MB.CHARS).find(k => k !== myId);""",
    """    const myId = picked, oppId = Object.keys(MB.CHARS).find(k => k !== myId && (MB.ITEM_RULE_OPEN || MB.CHARS[k].builtin));""")
# 능력 시연 극장: 옛 시나리오·옛 상대를 쓰므로 닫혀 있으면 캐릭터 고르기 화면(능력 보기)으로
rep("""  MB.openSkillTheater = (mode, id) => openSkillTheater3D(mode, id).catch(err => {""",
    """  MB.openSkillTheater = (mode, id) => (!MB.ITEM_RULE_OPEN ? Promise.resolve(openBiWin()) : openSkillTheater3D(mode, id)).catch(err => {""")
# 아이템 창: 닫혀 있으면 열지 않음 (왓슨 정석 단추 등)
rep("""  function openItemWin(tabMode) {
""", """  function openItemWin(tabMode) {
    if (!MB.ITEM_RULE_OPEN) return;
""")
# 랭킹 그림(지금은 숨은 영역): 오리지널 그림으로
rep("""    if ($('rankImg1')) $('rankImg1').src = MB.CHARS.white_leonardo.img;
    if ($('rankImg2')) $('rankImg2').src = MB.CHARS.nirvana.img;""", """    if ($('rankImg1')) $('rankImg1').src = MB.ITEM_RULE_OPEN ? MB.CHARS.white_leonardo.img : MB.CHARS.bi_ttukttak.img;
    if ($('rankImg2')) $('rankImg2').src = MB.ITEM_RULE_OPEN ? MB.CHARS.nirvana.img : MB.CHARS.bi_neon.img;""")
rep("""      selectedRule = bt.dataset.rule; MB.sfx('click');""", """      if (bt.dataset.rule === 'items' && !MB.ITEM_RULE_OPEN) return;
      selectedRule = bt.dataset.rule; MB.sfx('click');""")
rep("""    const isBuiltin = Boolean(MB.CHARS[mine] && MB.CHARS[mine].builtin);""",
"""    if (!MB.ITEM_RULE_OPEN && !(MB.CHARS[mine] && MB.CHARS[mine].builtin)) mine = 'bi_moru';
    const isBuiltin = Boolean(MB.CHARS[mine] && MB.CHARS[mine].builtin);""")
rep("""</style>
</head>""", """body.itemRuleClosed #ruleBar [data-rule="items"]{display:none!important}
body.itemRuleClosed #ruleBar{grid-template-columns:1fr!important}
body.itemRuleClosed #startModal .sm-deck{display:none!important}
</style>
</head>""")
open(path, 'w', encoding='utf-8').write(s); print('ok')
