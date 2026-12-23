"""M-007 홀짝 고른 표시 (2026-12-23): 고른 홀/짝 단추가 빛만 나던 것 → 금색 단추 그림(art/a/btn_gold_a01.webp, 제미나이)으로 바뀜, 글자는 진한 갈색
사용: python3 -I patch_ui_b4_parity.py <html>"""
import sys
P = sys.argv[1]; s = open(P, encoding='utf-8').read()
a = "body.artA #oddBtn.parity-on,body.artA #evenBtn.parity-on{filter:drop-shadow(0 0 10px #ffe27a) brightness(1.08)}"
assert s.count(a) == 1
s = s.replace(a, "body.artA #oddBtn.parity-on,body.artA #evenBtn.parity-on{background:url(art/a/btn_gold_a01.webp) center/100% 100% no-repeat!important;color:#5a3500!important;text-shadow:0 1px 0 #fff3c0!important;filter:drop-shadow(0 0 8px #ffe27a)}\nbody.artA #oddBtn.parity-on small,body.artA #evenBtn.parity-on small{color:#6b4200!important}")
open(P, 'w', encoding='utf-8').write(s); print('ok')
