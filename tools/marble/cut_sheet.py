"""흰 배경 그림 시트(제미나이) -> 물건별 투명 webp.
사용: python3 -I cut_sheet.py sheet.png out_prefix cols rows name1,name2,... [maxside]
- 칸(cols x rows)마다 가장 큰 덩어리 하나를 골라 배경(가장자리에서 이어진 흰색)을 투명하게 한다.
- 물건 안쪽의 흰색(예: 흰 꽃)은 가장자리와 이어지지 않으면 남는다.
- 바닥 접점(foot)은 불투명 영역 맨 아래 줄의 가운데. 결과 json에 w,h,foot_x,foot_y(0~1) 기록.
- 그림자(연한 회색)는 남길 수 있게 문턱값을 낮게 둔다. 칸 경계에 걸친 물건은 잘릴 수 있으니 결과를 확대해서 확인할 것.
"""
import sys, json
import numpy as np, cv2
from PIL import Image

src, pre, cols, rows, names = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5].split(',')
maxside = int(sys.argv[6]) if len(sys.argv) > 6 else 512
bgthr = int(sys.argv[7]) if len(sys.argv) > 7 else 18   # 흰 배경으로 볼 문턱 (빛무리가 남으면 크게)
im = np.array(Image.open(src).convert('RGB'))
H, W = im.shape[:2]
info = {}
for k, name in enumerate(names):
    r, c = divmod(k, cols)
    y0, y1 = r * H // rows, (r + 1) * H // rows
    x0, x1 = c * W // cols, (c + 1) * W // cols
    cell = im[y0:y1, x0:x1].copy()
    h, w = cell.shape[:2]
    # 배경 = 흰색에 가까운 곳 중 가장자리와 이어진 곳
    dist = (255 - cell.astype(np.int16)).max(2)          # 0 = 완전 흰색
    near_white = (dist < bgthr).astype(np.uint8)
    n, lab = cv2.connectedComponents(near_white, connectivity=4)
    edge_labels = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(edge_labels)) & (near_white > 0)
    fg = (~bg).astype(np.uint8)
    fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n2, lab2, st, _ = cv2.connectedComponentsWithStats(fg)
    if n2 <= 1:
        print('empty', name); continue
    big = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    keep = np.zeros_like(fg)
    area_big = st[big, cv2.CC_STAT_AREA]
    for i in range(1, n2):   # 큰 덩어리 + 그 근처의 작은 조각(꽃잎 등)
        if i == big or (st[i, cv2.CC_STAT_AREA] > area_big * 0.02):
            keep[lab2 == i] = 1
    # 가장자리 부드럽게: 배경과의 거리로 알파
    alpha = cv2.GaussianBlur(keep.astype(np.float32), (3, 3), 0)
    # 흰 테두리 남은 것 줄이기: 가장자리 1px 픽셀은 흰색 섞임을 덜어냄
    a8 = (np.clip(alpha, 0, 1) * 255).astype(np.uint8)
    # 흰 바탕 위 연한 회색 그림자 -> 투명한 어두운 그림자 (흰 얼룩 방지)
    c16 = cell.astype(np.int32)
    lum = (c16[:, :, 0] * 299 + c16[:, :, 1] * 587 + c16[:, :, 2] * 114) // 1000
    sat = c16.max(2) - c16.min(2)
    ys_, xs_ = np.where(keep > 0)
    lowband = np.zeros_like(keep, dtype=bool)
    top_, bot_ = ys_.min(), ys_.max()
    lowband[int(bot_ - (bot_ - top_) * .35):, :] = True   # 물건 아래쪽 35%에서만 (위쪽 흰 김·밝은 돌은 그대로)
    shadow = (keep > 0) & (sat < 10) & (lum > 190) & lowband
    sa = np.clip((255 - lum) * 2.4, 0, 255).astype(np.uint8)
    a8 = np.where(shadow, np.minimum(a8, sa), a8)
    cell = cell.copy(); cell[shadow] = (38, 46, 40)
    ys, xs = np.where(keep > 0)
    bx0, bx1, by0, by1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    pad = 4
    bx0, by0 = max(0, bx0 - pad), max(0, by0 - pad)
    bx1, by1 = min(w, bx1 + pad), min(h, by1 + pad)
    touches = bx0 == 0 or by0 == 0 or bx1 == w or by1 == h
    rgba = np.dstack([cell, a8])[by0:by1, bx0:bx1]
    # 바닥 접점: 불투명(>200) 맨 아래 5% 줄들의 가운데
    solid = rgba[:, :, 3] > 200
    rr = np.where(solid.any(1))[0]
    bottom = rr.max()
    band = solid[max(0, bottom - max(2, int(solid.shape[0] * .05))):bottom + 1]
    cx = np.where(band.any(0))[0]
    foot_x = (cx.min() + cx.max()) / 2 / rgba.shape[1]
    foot_y = (bottom + 1) / rgba.shape[0]
    out = Image.fromarray(rgba)
    s = maxside / max(out.size)
    if s < 1:
        out = out.resize((max(1, round(out.width * s)), max(1, round(out.height * s))), Image.LANCZOS)
    fn = f'{pre}{name}.webp'
    out.save(fn, quality=90)
    info[name] = dict(w=out.width, h=out.height, foot_x=round(foot_x, 3), foot_y=round(foot_y, 3), touches_cell_edge=bool(touches))
    print(fn, out.size, 'foot', round(foot_x, 3), round(foot_y, 3), 'EDGE!' if touches else '')
json.dump(info, open(pre + 'info.json', 'w'), indent=1)
