"""M-008 칸 윗면 그림을 깨끗한 tile_a02 로 (2026-12-23)
tile_a01 은 제미나이 반짝 표시가 오른쪽 아래 모서리에 있던 그림. tile_a02 는 제미나이에서 흰 바탕 가운데 작게 다시 뽑아(표시가 칸 밖에 오게) 칸만 잘라 낸 것(바깥 투명).
사용: python3 -I patch_ui_b3_tile.py <html>"""
import sys
P = sys.argv[1]; s = open(P, encoding='utf-8').read()
a = "tile: 'tile_a01.webp',"
assert s.count(a) == 1
s = s.replace(a, "tile: 'tile_a02.webp',")
open(P, 'w', encoding='utf-8').write(s); print('ok')
