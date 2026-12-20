import sys
for path in sys.argv[1:]:
    s=open(path,encoding='utf-8').read()
    def rep(a,b):
        global s
        assert s.count(a)==1,(path,a[:60]); s=s.replace(a,b)
    # 칸 앞쪽에 줄 세우기: 줄 방향(u)으로 4자리, 보는 쪽(o)으로 조금 앞. 도착하면 조금 작아짐
    rep("const b=BD[T], [lx,ly]=b.L[0], lw=b.lw, piece=lw*.62;",
        "const b=BD[T], [lx,ly]=b.L[0], lw=b.lw, piece=lw*.62;\n"
        "  /* 랜드마크 칸 앞쪽 줄 세우기 자리: 줄 방향 u, 보는 쪽 o (칸 밖으로 안 나감) */\n"
        "  const ux=b.L[1][0]-lx, uy=b.L[1][1]-ly, ul=Math.hypot(ux,uy), u=[ux/ul,uy/ul], o=u[1]<0?[-u[1],u[0]]:[u[1],-u[0]];\n"
        "  const o2=o[1]>0?o:[-o[0],-o[1]];\n"
        "  const slot=s=>[lx+u[0]*s*lw+o2[0]*.24*lw, ly+u[1]*s*lw+o2[1]*.24*lw];\n"
        "  const QS=.64; /* 칸에 선 뒤 크기 (piece 대비) */")
    rep("{left:((lx-lw*.36)/W*100)+'%',top:((ly+lw*.18)/H*100)+'%'}],380,{easing:'ease-out'});",
        "{left:(slot(.42)[0]/W*100)+'%',top:((slot(.42)[1]+4)/H*100)+'%'}],380,{easing:'ease-out'});\n"
        "  neon.style.zIndex=Math.round(slot(.42)[1]+4); neon.animate([{transform:'translate(-50%,-100%) scale(1)'},{transform:`translate(-50%,-100%) scale(${QS/1.1})`}],{duration:250*SLOW,fill:'forwards'});")
    rep("const spots=[[lx+lw*.30,ly+lw*.20],[lx+lw*.06,ly+lw*.32],[lx+lw*.42,ly+lw*.04]];",
        "const spots=[slot(.14),slot(-.14),slot(-.42)];")
    # 마지막 한 칸에서 작아지며 착지
    rep("for(const [nx,ny] of pts){", "for(const [pk,[nx,ny]] of pts.entries()){ const isL=pk===pts.length-1, b0=isL?1:1, b1=isL?QS:1;")
    rep("scale(${1-Math.sin(t*Math.PI)*.06},${1+Math.sin(t*Math.PI)*.08})`;", "scale(${(b0+(b1-b0)*t)*(1-Math.sin(t*Math.PI)*.06)},${(b0+(b1-b0)*t)*(1+Math.sin(t*Math.PI)*.08)})`;")
    rep("v.e.animate([{transform:'translate(-50%,-100%) scale(1.1,.82)'},{transform:'translate(-50%,-100%) scale(1)'}],{duration:140*SLOW});",
        "const sc=b1;\n"
        "      v.e.animate([{transform:`translate(-50%,-100%) scale(${1.1*sc},${.82*sc})`},{transform:`translate(-50%,-100%) scale(${sc})`}],{duration:140*SLOW,fill:'forwards'});")
    open(path,'w',encoding='utf-8').write(s); print('ok',path)
