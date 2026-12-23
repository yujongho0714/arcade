"""가로 고정 보완 (2026-12-23): 폴드 폰 펼친 화면(거의 정사각형)은 '가로로 돌려 주세요'가 뜨지 않게 — 세로로 길쭉할 때(가로:세로 3:4보다 좁을 때)만 띄움
사용: python3 -I patch_ui_b5b_fold.py <html>"""
import sys
P = sys.argv[1]; s = open(P, encoding='utf-8').read()
a = "@media (orientation:portrait){#rotAsk{display:flex;"
assert s.count(a) == 1
s = s.replace(a, "@media (orientation:portrait) and (max-aspect-ratio:3/4){#rotAsk{display:flex;")
open(P, 'w', encoding='utf-8').write(s); print('ok')
