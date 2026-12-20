"""모두의마블 아이템 장착 규칙 캐릭터를 우리 캐릭터 8명으로 (patch_ui_a7b_hist 뒤) - 2026-12-21
종호 님 00:5x "우리 캐릭터 8명으로 바꿔 다시 열기 (GPT 추천)". GPT 사전기획 계획 A 보완(originals/gpt_review_itemrule_20261221.md).
- 옛 id·엔진 판정·밸런스는 그대로, 화면에 보이는 이름·그림·색만 짝 캐릭터로 (옷 갈아입히기)
  모루=katrina 뇌온=dennis 루핀=rolland 통통=helen 몽글=psyche 노바=mirage 뚝딱=white_leonardo 하람=watson
- 짝 없는 nirvana·bari·ian은 은퇴: 고르기 목록·컴퓨터 후보·시연 상대·?auto=·start()에서 막음 (객체는 남겨 오류 막음)
- 게임 글자 속 옛 이름도 짝 이름으로 (받침 맞춰 조사 고침)
- 아이템 규칙은 아직 닫힘(ITEM_RULE_OPEN=false). 아이템 이름·그림·창을 바꾼 뒤 연다
사용: python3 -I patch_ui_a8_reskin.py marble/index.html
"""
import re, sys
path = sys.argv[1]
s = open(path, encoding='utf-8').read()
assert 'MB.RETIRED' not in s, 'already patched'


def rep(a, b, count=1):
    global s
    n = s.count(a)
    assert n == count, (n, a[:120])
    s = s.replace(a, b)

# 1) 글자 속 옛 이름 → 짝 이름 (그림 base64에는 한글이 없음)
JOSA_FIX = {'가': '이', '는': '은', '를': '을', '와': '과', '로': '으로', '야': '이야', '여': '이여'}
NAMES = [('믹스 프시케', '몽글', False), ('프시케', '몽글', False), ('믹스 미라쥬', '노바', True), ('미라쥬', '노바', True),
         ('화이트 레오나르도', '뚝딱', False), ('레오나르도', '뚝딱', False), ('왓슨', '하람', True), ('헬렌', '통통', True),
         ('롤랑', '루핀', True), ('카트리나', '모루', True), ('데니스', '뇌온', False)]
cnt = {}
for old, new, same in NAMES:
    if same:
        n = s.count(old); s = s.replace(old, new); cnt[old] = n; continue
    # 받침이 달라지는 이름: 뒤 조사 고치기
    def f(m):
        j = m.group(1) or ''
        return new + JOSA_FIX.get(j, j)
    s, n = re.subn(re.escape(old) + r'(가|는|를|와|로|야|여)?(?![가-힣])', f, s)
    s, n2 = re.subn(re.escape(old), new, s)
    cnt[old] = n + n2
print('이름 바꿈', cnt)

# 2) 옷 갈아입히기 + 은퇴 (그림 읽기(imgsPromise)보다 앞, 캐릭터 정의 바로 뒤)
rep("""  BI.forEach(c => {
    MB.BI_KITS[c.id] = Object.assign({ items: c.items || [] }, c.kit);""", """  BI.forEach(c => {
    MB.BI_KITS[c.id] = Object.assign({ items: c.items || [] }, c.kit);""")
i = s.index("  BI.forEach(c => {\n    MB.BI_KITS[c.id]")
j = s.index("\n  });\n", i) + len("\n  });\n")
SKIN = r'''  /* [아이템 규칙 캐릭터 = 우리 캐릭터] 옛 id·판정은 그대로, 보이는 이름·그림·색만 짝 캐릭터로 (2026-12-21 종호 님) */
  MB.SKIN = { katrina: 'bi_moru', dennis: 'bi_neon', rolland: 'bi_lupin', helen: 'bi_tongtong', psyche: 'bi_monggeul', mirage: 'bi_nova', white_leonardo: 'bi_ttukttak', watson: 'bi_haram' };
  MB.RETIRED = ['nirvana', 'bari', 'ian'];
  Object.keys(MB.SKIN).forEach(o => { const c = MB.CHARS[o], n = MB.CHARS[MB.SKIN[o]]; if (!c || !n) return;
    c.name = n.name; c.img = n.img; c.color = n.color; c.tier = '아이템 규칙'; c.role = ''; c.skinOf = n.id; });
  MB.RETIRED.forEach(o => { const c = MB.CHARS[o]; if (!c) return; c.retired = true; c.name = MB.CHARS.bi_moru.name; c.img = MB.CHARS.bi_moru.img; c.color = MB.CHARS.bi_moru.color; });
  MB.charOk = id => Boolean(MB.CHARS[id] && !MB.CHARS[id].retired);
'''
s = s[:j] + SKIN + s[j:]

# 3) 은퇴 캐릭터 막기: 고르기 목록·컴퓨터 후보·시연 상대·start
rep("""  const ruleChars = () => Object.values(MB.CHARS).filter(c => (selectedRule === 'builtin') === Boolean(c.builtin));""",
    """  const ruleChars = () => Object.values(MB.CHARS).filter(c => !c.retired && (selectedRule === 'builtin') === Boolean(c.builtin));""")
rep("""    if (!MB.ITEM_RULE_OPEN && !(MB.CHARS[mine] && MB.CHARS[mine].builtin)) mine = 'bi_moru';""",
    """    if (!MB.ITEM_RULE_OPEN && !(MB.CHARS[mine] && MB.CHARS[mine].builtin)) mine = 'bi_moru';
    if (!MB.charOk(mine)) mine = MB.ITEM_RULE_OPEN && MB.CHARS[mine] && !MB.CHARS[mine].builtin ? 'katrina' : 'bi_moru';""")
rep("""    const allIds = Object.keys(MB.CHARS).filter(id => Boolean(MB.CHARS[id].builtin) === isBuiltin);""",
    """    const allIds = Object.keys(MB.CHARS).filter(id => MB.charOk(id) && Boolean(MB.CHARS[id].builtin) === isBuiltin);""")
rep("""    const myId = picked, oppId = Object.keys(MB.CHARS).find(k => k !== myId && (MB.ITEM_RULE_OPEN || MB.CHARS[k].builtin));""",
    """    const myId = picked, myB = Boolean(MB.CHARS[myId] && MB.CHARS[myId].builtin), oppId = Object.keys(MB.CHARS).find(k => k !== myId && MB.charOk(k) && Boolean(MB.CHARS[k].builtin) === myB);""")
rep("""    const oppId = (sc.opp && MB.CHARS[sc.opp] && sc.opp !== chObj.id) ? sc.opp : Object.keys(MB.CHARS).find(k => k !== chObj.id);""",
    """    const oppId = (sc.opp && MB.charOk(sc.opp) && sc.opp !== chObj.id) ? sc.opp : Object.keys(MB.CHARS).find(k => k !== chObj.id && MB.charOk(k) && Boolean(MB.CHARS[k].builtin) === Boolean(chObj.builtin));""")
# 능력 시연: 캐릭터 능력 규칙 캐릭터(builtin)는 언제나 캐릭터 고르기 화면으로
rep("""  MB.openSkillTheater = (mode, id) => (!MB.ITEM_RULE_OPEN ? Promise.resolve(openBiWin()) : openSkillTheater3D(mode, id))""",
    """  MB.openSkillTheater = (mode, id) => (!MB.ITEM_RULE_OPEN || (MB.CHARS[picked] || {}).builtin || !MB.charOk(picked) || (mode === 'char' ? !MB.charOk(id || picked) || (MB.CHARS[id || picked] || {}).builtin : !(MB.ITEMS && MB.ITEMS[id])) ? Promise.resolve(openBiWin()) : openSkillTheater3D(mode, id))""")
rep("""    const oppCh = MB.CHARS[sc.opp] || MB.CHARS.dennis;""", """    const oppCh = (MB.charOk(sc.opp) && MB.CHARS[sc.opp]) || MB.CHARS.dennis;""")
# 순위 그림: 언제나 우리 캐릭터
rep("""    if ($('rankImg2')) $('rankImg2').src = MB.ITEM_RULE_OPEN ? MB.CHARS.nirvana.img : MB.CHARS.bi_neon.img;""",
    """    if ($('rankImg2')) $('rankImg2').src = MB.CHARS.bi_neon.img;""")
open(path, 'w', encoding='utf-8').write(s)
print('ok')
