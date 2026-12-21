"""모두의마블 아이템 장착 규칙 다시 열기 (patch_ui_a9c_theater 뒤) - 2026-12-21
종호 님 00:5x "우리 캐릭터 8명으로 바꿔 다시 열기", 01:4x 시안 "좋아, 이대로". GPT 결과검수 조건(시연 33개 끝까지 3D·2D 금지 글자 0) 통과 뒤.
사용: python3 -I patch_ui_b0_open.py marble/index.html
"""
import sys
path = sys.argv[1]
s = open(path, encoding='utf-8').read()
assert s.count('MB.ITEM_RULE_OPEN = false;') == 1, 'flag not found'
assert 'MB._citemFix' in s, 'patch_ui_a9c_theater 먼저'
s = s.replace('MB.ITEM_RULE_OPEN = false;', 'MB.ITEM_RULE_OPEN = true;')
# 규칙 줄이 보이면 설정 창이 넘치지 않게 판 그림·능력 칸을 조금 줄임
a = "      $('smcRuleLine').style.display = MB.ITEM_RULE_OPEN ? '' : 'none';"
assert s.count(a) == 1
s = s.replace(a, a + "\n      $('smC').classList.toggle('rule-on', !!MB.ITEM_RULE_OPEN);")
CSS = '''
/* 규칙 줄이 보일 때 (아이템 규칙 열림, 2026-12-21) */
#smC.rule-on .smc-maps{min-height:116px}
#smC.rule-on .smc-abil{height:96px}
@media (max-height:600px) and (orientation:portrait){#smC.rule-on .smc-maps{min-height:92px}#smC.rule-on .smc-abil{height:84px}#smC.rule-on .smc-line{height:56px}}
'''
i = s.index('</style>'); s = s[:i] + CSS + s[i:]
open(path, 'w', encoding='utf-8').write(s)
print('ok')
