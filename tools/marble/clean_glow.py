"""잘라낸 그림 위쪽에 남은 노란 빛무리(후광)를 지움. 바깥(투명)과 이어진 밝은 노란빛만 지우고,
물건 안쪽 밝은 곳(손바닥 등)과 아래쪽(받침)은 그대로 둔다.
사용: python3 -I clean_glow.py in.webp out.webp [위쪽비율=0.60]
2026-12-20 신의 손 조각상(sp_hand)에 씀. 결과는 반드시 크게 열어서 확인.
"""
import sys
import numpy as np, cv2
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]
top = float(sys.argv[3]) if len(sys.argv) > 3 else .60
a = np.array(Image.open(src).convert('RGBA')).astype(np.int32)
h = a.shape[0]
r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
lum = (r * 299 + g * 587 + b * 114) // 1000
cand = ((lum > 165) & (r - b > 5) & (al > 0)) | (al < 200)
cut = int(h * top)
cand[cut:] = (al[cut:] == 0)
n, lab = cv2.connectedComponents(cand.astype(np.uint8), connectivity=4)
outside = set(np.unique(lab[al == 0])) - {0}
rm = np.isin(lab, list(outside)) & (al > 0)
a[rm, 3] = 0
ys = np.where(a[..., 3].max(1) > 0)[0]
a = a[ys.min():]
Image.fromarray(a.astype(np.uint8)).save(dst, quality=90)
print(dst, a.shape[1], a.shape[0], 'removed', int(rm.sum()))
