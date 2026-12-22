"""M-005: 도시 이름·소유 표시를 4번 '색 명패'(MB.BOARD_STYLE 'C')로 정함 (2026-12-23 종호 님 선택)
사용: python3 -I patch_ui_b1b_style.py <html>"""
import sys
P = sys.argv[1]; s = open(P, encoding='utf-8').read()
a = "MB.BOARD_STYLE || 'O'"
assert s.count(a) == 2, s.count(a)
s = s.replace(a, "MB.BOARD_STYLE || 'C'")
open(P, 'w', encoding='utf-8').write(s); print('ok')
