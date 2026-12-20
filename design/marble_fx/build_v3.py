from PIL import Image; import base64, io, json
def enc(path, maxw=None, maxh=None, fmt='WEBP', q=88):
    im=Image.open(path)
    if maxw or maxh: im.thumbnail((maxw or 9999, maxh or 9999), Image.LANCZOS)
    b=io.BytesIO()
    if fmt=='JPEG': im.convert('RGB').save(b,'JPEG',quality=q); mime='jpeg'
    else: im.save(b,'WEBP',quality=q); mime='webp'
    return f'data:image/{mime};base64,'+base64.b64encode(b.getvalue()).decode()
IMG={}
for n in 'ABC':
    IMG['board'+n]=enc(f'sian/{n}.jpg',756,fmt='JPEG',q=82)
    IMG['lm'+n]=enc(f'fx/lm_{n}.png',260)
for f in ['dust','sparkle','beam','ring','impact']: IMG[f]=enc(f'fx/{f}.png',300)
for c in ['neon','moru','lupin','tongtong']: IMG[c]=enc(f'/home/claude/arcade/marble/bi/{c}.webp',None,200)
IMG['icon']=enc('/home/claude/arcade/marble/bi/neon_1.webp',160)
# 칸 가운데 좌표 (판 그림 756x1344 기준). L[0]=랜드마크 칸, 왼쪽 줄로 멀어짐. R[0]=모서리 오른쪽 첫 칸
B={
 'A':{'corner':[380,836],'L':[[295,762],[229,717],[163,672],[97,627]],'R':[[462,765],[528,720],[594,675]],'lw':80},
 'B':{'corner':[380,858],'L':[[300,828],[250,790],[198,748],[140,712]],'R':[[470,830],[530,787],[582,746]],'lw':88},
 'C':{'corner':[380,833],'L':[[320,780],[286,757],[252,734],[218,711]],'R':[[430,770],[465,747],[500,724]],'lw':76},
}
VIC={'A':[['moru','L',2],['lupin','R',0],['tongtong','R',1]],
     'B':[['moru','L',3],['lupin','R',0],['tongtong','R',1]],
     'C':[['moru','L',3],['lupin','R',0],['tongtong','R',2]]}
tpl=open('tpl_v3.html').read()
html=tpl.replace('__I__',json.dumps(IMG)).replace('__B__',json.dumps(B)).replace('__V__',json.dumps(VIC))
open('marble_magnet_board_v3.html','w').write(html); print(len(html))
