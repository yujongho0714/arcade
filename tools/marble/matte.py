import sys, numpy as np
from PIL import Image
# 사용: matte.py screenshot.jpg cell cols rows count gap(blockgap=10) sizes(w:h,...) outprefix names
src, cell, cols, rows, gap = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), 10
sizes=[tuple(map(int,x.split(':'))) for x in sys.argv[5].split(',')]; pre=sys.argv[6]; names=sys.argv[7].split(',')
im=np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
off=rows*cell+gap
for k,(w,h) in enumerate(sizes):
    x0=(k%cols)*cell; y0=(k//cols)*cell
    B=im[y0:y0+h, x0:x0+w]; Wt=im[off+y0:off+y0+h, x0:x0+w]
    a=1-((Wt-B).mean(2)/255.0); a=np.clip((a-0.03)/0.94,0,1)
    col=np.where(a[...,None]>0.02, B/np.maximum(a[...,None],1e-3), 0); col=np.clip(col,0,255)
    rgba=np.dstack([col, a*255]).astype(np.uint8)
    ys,xs=np.where(rgba[...,3]>8); rgba=rgba[ys.min():ys.max()+1, xs.min():xs.max()+1]
    Image.fromarray(rgba).save(f'{pre}{names[k]}.webp', quality=90); print(names[k], rgba.shape[1], rgba.shape[0])
