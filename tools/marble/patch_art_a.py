"""판 그림 A '하늘 장난감' (제미나이 그림) - marble/index.html (patch_review1 뒤)
2026-12-20. 종호 님 13:00 "맵이나 주사위 칸이나 아직 다 코드로 대충 떼운거잖아", 15:1x 테마 A 확정.
- 그림은 marble/art/a/*.webp (파일 이름에 버전 a01을 붙임: 바뀌면 이름을 바꾼다. 서비스워커가 ?v= 를 무시하므로)
- 필수 그림(sky, ground, tile)이 모두 읽혀야 한꺼번에 켠다. 하나라도 실패하면 옛 코드 그림 그대로.
- 수상도시 맵(water)은 이번엔 그대로 옛 그림.
- 평면 그림(땅·칸 윗면)은 고정 월드 축(1,0,0,1)으로 plane()에 깐다 (frameFor 회전에 안 따라감).
- 세운 그림(공원 소품·특수칸 소품·신의 손)은 iso>0.5일 때만, 화면 y 정렬에 넣는다. 받침 폭은 칸 폭 안.
- GPT 사전검수 1: 말이 들린 칸(신의 손 블록·고르기 들림)을 따라 올라가게.
"""
import sys
path = sys.argv[1]
s = open(path, encoding='utf-8').read()

def rep(a, b, count=1):
    global s
    n = s.count(a)
    assert n == count, (n, a[:100])
    s = s.replace(a, b)

# ---------- 1) 그림 읽기 ----------
rep("""  MB.BLD_IMG = {};
  MB.loadImages(MB.BLD_SRC).then(r => { MB.BLD_IMG = r; }).catch(() => {});""",
"""  MB.BLD_IMG = {};
  MB.loadImages(MB.BLD_SRC).then(r => { MB.BLD_IMG = r; }).catch(() => {});
  /* [판 그림 A] 하늘 장난감 테마 (제미나이 그림). 필수 그림이 다 읽혀야 켬, 아니면 옛 코드 그림 */
  MB.ART_A = null;
  MB.ART_A_FILES = {
    sky: 'sky_a01.webp', ground: 'ground_a01.webp', tile: 'tile_a01.webp',
    tree: 'park_tree_a01.webp', pine: 'park_pine_a01.webp', bush: 'park_bush_a01.webp', bench: 'park_bench_a01.webp', lamp: 'park_lamp_a01.webp', tulip: 'park_tulip_a01.webp',
    sp_start: 'sp_start_a01.webp', sp_jail: 'sp_jail_a01.webp', sp_olympic: 'sp_olympic_a01.webp', sp_train: 'sp_train_a01.webp', sp_key: 'sp_key_a01.webp', sp_hand: 'sp_hand_a01.webp', soil: 'soil_a01.webp',
    dice1: 'dice1_a01.webp', dice2: 'dice2_a01.webp', dice3: 'dice3_a01.webp', dice4: 'dice4_a01.webp', dice5: 'dice5_a01.webp', dice6: 'dice6_a01.webp',
    arc: 'arc_a01.webp', btn_pink: 'btn_pink_a01.webp', btn_blue: 'btn_blue_a01.webp', btn_cream: 'btn_cream_a01.webp' /* 다음: badge_y·badge_r·needle 그림이 생기면 여기에 넣기 (코드는 준비됨) */
  };
  MB.ART_A_NEED = ['sky', 'ground', 'tile'];
  (function () {
    const m = {};
    Object.entries(MB.ART_A_FILES).forEach(([k, f]) => { m[k] = 'art/a/' + f; });
    MB.loadImages(m).then(r => Promise.all(Object.values(r).map(im => (im.naturalWidth && im.decode) ? Promise.race([im.decode().catch(() => {}), new Promise(z => setTimeout(z, 600))]) : null)).then(() => r)) /* decode()가 끝나지 않는 브라우저가 있음(2026-12-20 PC 앱 브라우저에서 확인) → 0.6초까지만 기다림 */
      .then(r => {
        const ok = k => r[k] && r[k].naturalWidth > 0;
        if (!MB.ART_A_NEED.every(ok)) return;
        const a = {}; Object.keys(r).forEach(k => { if (ok(k)) a[k] = r[k]; });
        a.soilBand = .6; /* 흙 띠 그림 높이 중 판 두께에 맞출 비율 (아래 뿌리는 더 내려옴) */
        MB.ART_A = a;
      }).catch(() => {});
  })();""")

# ---------- 2) View: 그림 도우미 ----------
rep("""    drawClouds(c) {
      const t = this.time;""",
"""    /* [판 그림 A] 켜져 있으면 그림 묶음, 아니면 null */
    art() { const A = MB.ART_A; return (A && this.g.mapMode !== 'water') ? A : null; }
    /* 세운 그림을 칸 폭 안에 맞춰 그림: 받침 폭 = 칸 화면 폭 × wFrac, 발 위치 = (gx,gy,z) */
    drawArtSprite(c, im, gx, gy, z, wFrac, footY, alpha) {
      const tw = this.U * 1.4142; /* 칸 하나의 화면 폭(45도 회전 마름모 가로) */
      const w = tw * wFrac, h = w * im.naturalHeight / im.naturalWidth;
      if (w < 3) return;
      const p = this.proj(gx, gy, z);
      const spr = this.lmMip(im, 'art_' + (im.src || '').slice(-24), Math.ceil(w * (this.dpr || 1)));
      c.save(); if (alpha != null) c.globalAlpha = alpha;
      c.imageSmoothingEnabled = true; c.imageSmoothingQuality = 'high';
      c.drawImage(spr, p.x - w / 2, p.y - h * (footY || .98), w, h);
      c.restore();
    }
    drawSkyArt(c) {
      const im = this.art().sky, W = this.W, H = this.H;
      const s = Math.max(W / im.naturalWidth, H / im.naturalHeight) * 1.06;
      const w = im.naturalWidth * s, h = im.naturalHeight * s;
      const px = (this.focusX - 4.5) * 3, py = (this.focusY - 4.5) * 2; /* 카메라가 움직이면 하늘은 조금만 */
      c.save(); c.imageSmoothingEnabled = true; c.drawImage(im, (W - w) / 2 - px, (H - h) / 2 - py, w, h); c.restore();
    }
    drawBaseArt(c) {
      const A = this.art(), x0 = -.32, x1 = 9.32, zt = .06, zb = -1.05;
      /* 떠 있는 섬 옆면: 흙 띠 그림(soil)을 앞쪽 두 면에 정확히 붙임 (그림이 없으면 흙색 면) */
      const face = (ax, ay, bx, by, dark) => {
        const O = this.proj(ax, ay, zt), P1 = this.proj(bx, by, zt), Q = this.proj(ax, ay, zb);
        if (A.soil) {
          const im = A.soil, iw = im.naturalWidth, ih = im.naturalHeight;
          const segs = Math.max(1, Math.round(Math.hypot(bx - ax, by - ay) / ((zt - zb) * iw / ih) * .9));
          c.save();
          c.transform((P1.x - O.x) / (segs * iw), (P1.y - O.y) / (segs * iw), (Q.x - O.x) / (ih * A.soilBand), (Q.y - O.y) / (ih * A.soilBand), O.x, O.y);
          if (dark && 'filter' in c) c.filter = 'brightness(.82)';
          c.imageSmoothingEnabled = true;
          for (let i = 0; i < segs; i++) c.drawImage(im, i * iw - .5, 0, iw + 1, ih);
          c.restore();
        } else {
          this.poly(c, [O, P1, this.proj(bx, by, zb), Q], dark ? '#7a4a2a' : '#8f5a33', null);
        }
      };
      if (this.iso > .03) { face(x0, x1, x1, x1, false); face(x1, x0, x1, x1, true); }
      /* 윗면 잔디 + 가운데 공원 땅 (위에서 본 그림을 고정 축으로) */
      this.poly(c, this.P([[x0, x0], [x1, x0], [x1, x1], [x0, x1]], zt), '#80c652', null);
      this.plane(c, 1, 1, zt + .005, 1, 0, 0, 1, cc => { cc.imageSmoothingEnabled = true; cc.drawImage(A.ground, 0, 0, 700, 700); });
    }
    /* 가운데 공원 소품 자리 (격자 좌표, 연못·길을 피하고 키 큰 것은 앞쪽 가운데) */
    artProps() {
      return this._artProps || (this._artProps = [
        ['tree', 6.35, 6.55, .62], ['pine', 7.15, 4.85, .44], ['pine', 4.9, 7.2, .44], ['bush', 2.4, 7.1, .5],
        ['bush', 7.2, 7.25, .42], ['tulip', 2.15, 2.25, .42], ['tulip', 5.6, 2.35, .4], ['bench', 6.2, 3.05, .5],
        ['lamp', 5.45, 5.45, .2], ['bush', 3.4, 2.0, .36], ['tulip', 1.75, 6.2, .36]
      ]);
    }

    drawClouds(c) {
      const t = this.time;""")

# ---------- 3) draw(): 하늘·받침·가운데·소품 ----------
rep("""      this.drawClouds(c);
      this.drawBase(c);
      this.drawCenter(c);
      const items = [];""",
"""      const ART = this.art();
      if (ART) { this.drawSkyArt(c); this.drawBaseArt(c); }
      else { this.drawClouds(c); this.drawBase(c); this.drawCenter(c); }
      const items = [];
      if (ART && this.iso > .5) {
        for (const [k, gx, gy, wf] of this.artProps()) {
          const im = ART[k]; if (!im) continue;
          items.push({ y: this.proj(gx, gy, 0).y, d: () => this.drawArtSprite(c, im, gx, gy, .02, wf) });
        }
      }""")
rep("""        if (t.kind === 'statue') items.push({ y: y + .4, d: () => this.drawStatue(c, t) });""",
"""        if (t.kind === 'statue') items.push({ y: y + .4, d: () => this.drawStatue(c, t) });
        else if (ART && this.iso > .5 && ART['sp_' + t.kind]) items.push({ y: y + .35, d: () => this.drawSpecialArt(c, t) });""")

# ---------- 4) 칸 윗면 그림 ----------
rep("""      const poly = this.P([[t.gx, t.gy], [t.gx + 1, t.gy], [t.gx + 1, t.gy + 1], [t.gx, t.gy + 1]], z);
      this.poly(c, poly, col.edge, null);
      const ins = .035;
      this.poly(c, this.P([[t.gx + ins, t.gy + ins], [t.gx + 1 - ins, t.gy + ins], [t.gx + 1 - ins, t.gy + 1 - ins], [t.gx + ins, t.gy + 1 - ins]], z), col.top, null);
""",
"""      const poly = this.P([[t.gx, t.gy], [t.gx + 1, t.gy], [t.gx + 1, t.gy + 1], [t.gx, t.gy + 1]], z);
      const ins = .035, ART = this.art();
      if (ART) {
        /* 크림색 장난감 칸 그림 (고정 축) + 특수칸은 그 칸 색을 살짝 */
        this.plane(c, t.gx, t.gy, z, 1, 0, 0, 1, cc => { cc.imageSmoothingEnabled = true; cc.drawImage(ART.tile, 0, 0, 100, 100); });
        if (t.kind !== 'city' && t.kind !== 'tour') { c.save(); c.globalAlpha = .38; c.globalCompositeOperation = 'multiply'; this.poly(c, this.P([[t.gx + .06, t.gy + .06], [t.gx + .94, t.gy + .06], [t.gx + .94, t.gy + .94], [t.gx + .06, t.gy + .94]], z), col.top, null); c.restore(); }
      } else {
        this.poly(c, poly, col.edge, null);
        this.poly(c, this.P([[t.gx + ins, t.gy + ins], [t.gx + 1 - ins, t.gy + ins], [t.gx + 1 - ins, t.gy + 1 - ins], [t.gx + ins, t.gy + 1 - ins]], z), col.top, null);
      }
""")
# 특수칸: 세운 그림이 있으면 바닥 코드 아이콘은 안 그림 (이름은 세운 그림 쪽에서)
rep("""      } else {
        this.plane(c, t.gx + .5, t.gy + .5, z, F.ux, F.uy, F.vx, F.vy, cc => this.drawSpecial(cc, t));
      }""",
"""      } else if (!(ART && this.iso > .5 && ART['sp_' + t.kind])) {
        this.plane(c, t.gx + .5, t.gy + .5, z, F.ux, F.uy, F.vx, F.vy, cc => this.drawSpecial(cc, t));
      }""")

# ---------- 5) 특수칸 세운 그림 + 이름표 ----------
rep("""    drawStatue(c, t) {""",
"""    drawSpecialArt(c, t) {
      const A = this.art(); const im = A && A['sp_' + t.kind]; if (!im) return;
      const z = .16 + this.liftOf(t.i) * .62;
      this.drawArtSprite(c, im, t.gx + .5, t.gy + .56, z, .9, .96);
      const NAME = { start: '출발', jail: '무인도', olympic: '올림픽', train: '열차여행', key: '황금열쇠' };
      const nm = NAME[t.kind]; if (!nm) return;
      this.artLabel(c, nm, t, z, '#fff6d8');
    }
    /* 칸 이름표: 앞 칸에 가려지지 않게 맨 마지막(_lmq)에 그림 */
    artLabel(c, nm, t, z, fill) {
      const draw = () => {
        const p = this.proj(t.gx + .5, t.gy + .5, z), U = this.U;
        c.save(); c.font = `900 ${Math.max(10, Math.round(U * .16))}px ${FONT}`; c.textAlign = 'center'; c.textBaseline = 'middle';
        c.lineJoin = 'round'; c.strokeStyle = 'rgba(40,28,10,.85)'; c.lineWidth = Math.max(3, U * .05); c.fillStyle = fill;
        c.strokeText(nm, p.x, p.y + U * .3); c.fillText(nm, p.x, p.y + U * .3); c.restore();
      };
      if (this._lmq) this._lmq.push(draw); else draw();
    }
    drawStatue(c, t) {""")
rep("""      if (this.g.mapMode === 'water') { this.drawHydrant(c, t, z, F); return; }
      this.drawGodHand(c, t, z, F, k);""",
"""      if (this.g.mapMode === 'water') { this.drawHydrant(c, t, z, F); return; }
      const A = this.art();
      if (A && A.sp_hand && k > .5) {
        const pl = .5 + .5 * Math.sin(this.time * 3 + t.i);
        this.drawArtSprite(c, A.sp_hand, t.gx + .5, t.gy + .56, z, .86, .96);
        this.artLabel(c, '신의 손', t, z, `rgba(255,243,191,${.85 + .15 * pl})`);
        return;
      }
      this.drawGodHand(c, t, z, F, k);""")

# ---------- 6) 말이 들린 칸을 따라감 (GPT 사전검수 1) ----------
rep("""      const gx = tk.gx + tk.ox, gy = tk.gy + tk.oy, z = .16;""",
"""      const gx = tk.gx + tk.ox, gy = tk.gy + tk.oy;
      if (!this._tileAt) { this._tileAt = {}; this.g.tiles.forEach(tt => { this._tileAt[tt.gx + ',' + tt.gy] = tt.i; }); }
      const _ti = this._tileAt[Math.floor(tk.gx) + ',' + Math.floor(tk.gy)];
      const z = .16 + (_ti != null && !tk.hop ? this.liftOf(_ti) * .62 : 0);""")

# ---------- 7) 주사위: 제미나이 주사위 그림 (없으면 옛 코드 주사위) ----------
i0 = s.index("        /* 3D 큐브 우측/하단 입체 베벨 면 */")
i1 = s.index("        c.restore();\n      }\n      /* 주사위 합계 홀로그램 배지 */")
old = s[i0:i1]
assert s.count(old) == 1
s = s[:i0] + """        const _dA = this.art(), _dImg = _dA && _dA['dice' + face];
        if (_dImg) {
          if (isDbl) { c.save(); c.shadowColor = '#ff2e93'; c.shadowBlur = s * .35; }
          const dw = s * 1.22, dh = dw * _dImg.naturalHeight / _dImg.naturalWidth;
          c.imageSmoothingEnabled = true; c.drawImage(_dImg, -dw / 2, -dh / 2, dw, dh);
          if (isDbl) c.restore();
        } else {
""" + old + """        }
""" + s[i1:]

# ---------- 8) 게이지 반원 틀 + ROLL·홀짝·메뉴 단추 그림 ----------
# arc_a01.webp: 640x320 근처, 반원 중심 (319.5, 319.5), 바깥 반지름 316.5, 남색 홈 183.5~260.5, 크림 테두리 260.5~316.5 (원본에서 잰 값)
rep("""    drawArc(vals, hitLim, goodLim) {
      const R = 115;""", """    drawArc(vals, hitLim, goodLim) {
      const ARC = MB.ART_A && MB.ART_A.arc ? MB.ART_A.arc : null;
      const AK = 146 / 316.5; /* 그림 바깥 반지름을 146으로 */
      const R = ARC ? Math.round(222 * AK) : 115; /* 홈 가운데 = 구역이 그려질 반지름 */
      this._arcR = R; this._arcArgs = [vals, hitLim, goodLim]; MB._arcUI = this;""")
rep("""      h += `<path d="${this.arcPath(2, 12, R)}" stroke="#090f2c" stroke-width="30" fill="none" stroke-linecap="round" opacity=".95"/>`;
      h += `<path d="${this.arcPath(2, 12, R)}" stroke="#1e293b" stroke-width="24" fill="none" stroke-linecap="round"/>`;
      for (const v of vals) h += `<path d="${this.arcPath(v - goodLim, v + goodLim, R)}" stroke="#38bdf8" stroke-opacity=".5" stroke-width="22" fill="none"/>`;
      for (const v of vals) h += `<path d="${this.arcPath(v - hitLim, v + hitLim, R)}" stroke="url(#arcHitG)" stroke-width="22" fill="none"/>`;
      for (let n = 2; n <= 12; n++) {
        const p = this.arcPt(n, R + 24), on = vals.includes(n);
        h += `<text x="${p[0].toFixed(1)}" y="${(p[1] + 4).toFixed(1)}" text-anchor="middle" font-size="${on ? 19 : 13}" font-weight="900" fill="${on ? '#fef08a' : '#ffffff77'}" stroke="${on ? '#0f172a' : 'none'}" stroke-width="${on ? 0.8 : 0}">${n}</text>`;
      }""", """      const ZW = ARC ? Math.round(77 * AK * .86) : 22;
      if (ARC) {
        h += `<image href="${ARC.src}" x="${(150 - 319.5 * AK).toFixed(1)}" y="${(150 - 319.5 * AK).toFixed(1)}" width="${(ARC.naturalWidth * AK).toFixed(1)}" height="${(ARC.naturalHeight * AK).toFixed(1)}" preserveAspectRatio="none"/>`;
      } else {
        h += `<path d="${this.arcPath(2, 12, R)}" stroke="#090f2c" stroke-width="30" fill="none" stroke-linecap="round" opacity=".95"/>`;
        h += `<path d="${this.arcPath(2, 12, R)}" stroke="#1e293b" stroke-width="24" fill="none" stroke-linecap="round"/>`;
      }
      for (const v of vals) h += `<path d="${this.arcPath(v - goodLim, v + goodLim, R)}" stroke="#38bdf8" stroke-opacity=".5" stroke-width="${ZW}" fill="none"/>`;
      for (const v of vals) h += `<path d="${this.arcPath(v - hitLim, v + hitLim, R)}" stroke="url(#arcHitG)" stroke-width="${ZW}" fill="none"/>`;
      for (let n = 2; n <= 12; n++) {
        const on = vals.includes(n);
        if (ARC) { /* 숫자는 크림 테두리 위에 */
          const p = this.arcPt(n, 288.5 * AK);
          h += `<text x="${p[0].toFixed(1)}" y="${(p[1] + 5).toFixed(1)}" text-anchor="middle" font-size="${on ? 17 : 13}" font-weight="900" fill="${on ? '#c2410c' : '#7a5a2e'}" stroke="${on ? '#fff7d6' : 'none'}" stroke-width="${on ? 3 : 0}" paint-order="stroke">${n}</text>`;
        } else {
          const p = this.arcPt(n, R + 24);
          h += `<text x="${p[0].toFixed(1)}" y="${(p[1] + 4).toFixed(1)}" text-anchor="middle" font-size="${on ? 19 : 13}" font-weight="900" fill="${on ? '#fef08a' : '#ffffff77'}" stroke="${on ? '#0f172a' : 'none'}" stroke-width="${on ? 0.8 : 0}">${n}</text>`;
        }
      }""")
rep("""    arcNeedle(x) { const n = $('gArcN'); if (!n) return; const p = this.arcPt(x, 118); n.setAttribute('x2', p[0]); n.setAttribute('y2', p[1]); }""",
    """    arcNeedle(x) { const n = $('gArcN'); if (!n) return; const p = this.arcPt(x, (this._arcR || 115) + 3); n.setAttribute('x2', p[0]); n.setAttribute('y2', p[1]); }""")
# 단추: 그림이 다 읽히면 body.artA 를 켬 (CSS는 맨 끝에 덧붙여 가장 나중에 적용)
rep("""        MB.ART_A = a;""", """        MB.ART_A = a;
        if (a.btn_pink && a.btn_blue && a.btn_cream) document.body.classList.add('artA');
        /* 그림이 읽히기 전에 게이지가 이미 그려졌으면 다시 그림 */
        try { if (MB._arcUI && MB._arcUI._arcArgs) MB._arcUI.drawArc(...MB._arcUI._arcArgs); } catch (e) {}""")
rep("""</head>""", """<style id="artA-css">
/* [판 그림 A] 제미나이 단추 그림 (그림이 다 읽혀야 body.artA) */
body.artA #rollBtn{background:url(art/a/btn_pink_a01.webp) center/100% 100% no-repeat!important;border:0!important;box-shadow:none!important;color:#fff!important;text-shadow:0 2px 0 #b3245a,0 0 8px rgba(120,10,50,.45)!important}
body.artA #rollBtn small{color:#fff!important;opacity:.95!important;text-shadow:0 1px 0 #b3245a!important}
body.artA #oddBtn,body.artA #evenBtn{background:url(art/a/btn_blue_a01.webp) center/100% 100% no-repeat!important;border:0!important;box-shadow:none!important;color:#fff!important;text-shadow:0 2px 0 #1f5f9a!important}
body.artA #oddBtn small,body.artA #evenBtn small{color:#eaf6ff!important}
body.artA #oddBtn.parity-on,body.artA #evenBtn.parity-on{filter:drop-shadow(0 0 10px #ffe27a) brightness(1.08)}
body.artA #menuBtn{background:url(art/a/btn_cream_a01.webp) center/100% 100% no-repeat!important;border:0!important;box-shadow:none!important;font-size:0!important;color:transparent!important}
body.artA #menuBtn::after{content:'';position:absolute;inset:0;margin:auto;width:46%;height:46%;background:#7a5a2e;-webkit-mask:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M19.4 13a7.6 7.6 0 0 0 0-2l2.1-1.6-2-3.5-2.5 1a7.4 7.4 0 0 0-1.7-1L15 3.3h-4l-.4 2.6a7.4 7.4 0 0 0-1.7 1l-2.5-1-2 3.5L6.6 11a7.6 7.6 0 0 0 0 2l-2.1 1.6 2 3.5 2.5-1a7.4 7.4 0 0 0 1.7 1l.4 2.6h4l.4-2.6a7.4 7.4 0 0 0 1.7-1l2.5 1 2-3.5zM13 15.5a3.5 3.5 0 1 1 0-7 3.5 3.5 0 0 1 0 7z' transform='translate(-1 0)'/%3E%3C/svg%3E") center/contain no-repeat;mask:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M19.4 13a7.6 7.6 0 0 0 0-2l2.1-1.6-2-3.5-2.5 1a7.4 7.4 0 0 0-1.7-1L15 3.3h-4l-.4 2.6a7.4 7.4 0 0 0-1.7 1l-2.5-1-2 3.5L6.6 11a7.6 7.6 0 0 0 0 2l-2.1 1.6 2 3.5 2.5-1a7.4 7.4 0 0 0 1.7 1l.4 2.6h4l.4-2.6a7.4 7.4 0 0 0 1.7-1l2.5 1 2-3.5zM13 15.5a3.5 3.5 0 1 1 0-7 3.5 3.5 0 0 1 0 7z' transform='translate(-1 0)'/%3E%3C/svg%3E") center/contain no-repeat}
</style>
</head>""")

# ---------- 9) 종호 님 15:42: 게이지·단추 작게, 내 차례에만, 판 가운데에, 도착 칸 미리 보기 ----------
# 원문: "주사위 게이지랑 이런 게 왤케 커 그리고 내차례 때만 나오면 되지 그리고 맵 가운데에 넣으면 되잖아 꼭 밑에 있어야해?
#        그럼 내가 어디로 가야할지도 안보이고 주사위 몇칸일 때 어디로 가지는지도 미리 알 수 있어야함"
rep("""         ROLL 버튼을 클릭하거나 눌렀다 떼는 순간 현재 게이지 바늘 위치(x)로 즉시 주사위를 굴립니다! */
      return new Promise(res => {""", """         ROLL 버튼을 클릭하거나 눌렀다 떼는 순간 현재 게이지 바늘 위치(x)로 즉시 주사위를 굴립니다! */
      return new Promise(res => {
        document.body.classList.add('myRoll'); /* 내 차례: 게이지·ROLL·홀짝 보이기 (판 가운데) */""")
rep("""          this.view.aimMap = null; this.view.aimTargetTile = -1;
          MB.sfx('click'); MB.unlockAudio();
          res(useCard === true""", """          this.view.aimMap = null; this.view.aimTargetTile = -1;
          document.body.classList.remove('myRoll');
          MB.sfx('click'); MB.unlockAudio();
          res(useCard === true""")
rep("""        try { return await ui.waitRoll(left); } finally { view.reach = null; }""",
    """        try { return await ui.waitRoll(left); } finally { view.reach = null; document.body.classList.remove('myRoll'); }""")
# 판 가운데 위치를 매 프레임 CSS 변수로 (캔버스는 화면 전체 fixed)
rep("""    draw(dt) {
      const c = this.ctx;
      this.cam();""", """    draw(dt) {
      const c = this.ctx;
      this.cam();
      if (document.body.classList.contains('myRoll')) {
        const a = this.proj(0, 9, 0), b = this.proj(9, 0, 0), m = this.proj(4.5, 4.5, 0);
        const bw = Math.abs(b.x - a.x);
        const gw = Math.max(140, Math.min(210, bw * .36));
        const k = Math.round(m.x) + ',' + Math.round(m.y) + ',' + Math.round(gw);
        if (k !== this._midKey) {
          this._midKey = k;
          const st = document.body.style;
          st.setProperty('--mx', m.x.toFixed(1) + 'px'); st.setProperty('--my', (m.y + gw * .2).toFixed(1) + 'px'); st.setProperty('--gw', gw.toFixed(1) + 'px');
        }
      }""")
# 도착 칸 미리 보기: 이모지 대신 둥근 숫자 표 (지금 바늘 칸은 크고 빨갛게)
rep("""        const txt = `🎲${diceNum}`;
        c.strokeText(txt, p.x, p.y); c.fillText(txt, p.x, p.y);""", """        const _badge = () => { c.save(); c.textAlign = 'center'; c.textBaseline = 'middle';
        const rad = isCurAim ? Math.max(12, this.U * .3) : Math.max(9, this.U * .21);
        c.shadowColor = 'rgba(0,0,0,.45)'; c.shadowBlur = isCurAim ? 10 : 5;
        c.fillStyle = isCurAim ? '#ff4d5e' : '#ffc93a'; c.strokeStyle = isCurAim ? '#fff' : '#7a4a00'; c.lineWidth = isCurAim ? 3 : 1.8;
        const _bA = this.art(), _bIm = _bA && (isCurAim ? _bA.badge_r : _bA.badge_y);
        if (_bIm) { c.shadowBlur = 0; const bs = rad * 2.5; c.drawImage(_bIm, p.x - bs / 2, p.y - bs / 2, bs, bs); }
        else { c.beginPath(); c.arc(p.x, p.y, rad, 0, 6.3); c.fill(); c.stroke(); }
        c.shadowBlur = 0;
        c.font = `900 ${Math.round(rad * 1.05)}px ${FONT}`;
        c.fillStyle = isCurAim ? '#fff' : '#4a2a00'; c.lineWidth = 3; c.strokeStyle = isCurAim ? 'rgba(120,0,20,.8)' : 'rgba(255,245,210,.9)'; c.lineJoin = 'round';
        c.strokeText(String(diceNum), p.x, p.y + 1); c.fillText(String(diceNum), p.x, p.y + 1);
        if (isCurAim) {
          c.font = `900 ${Math.max(11, Math.round(this.U * .15))}px ${FONT}`; c.lineWidth = 4; c.strokeStyle = 'rgba(0,0,0,.75)'; c.fillStyle = '#fff';
          const nm = t.n || ''; c.strokeText(nm, p.x, p.y - rad - 9); c.fillText(nm, p.x, p.y - rad - 9);
        }
        c.restore(); };
        if (this._lmq) this._lmq.push(_badge); else _badge();""")
rep("""</style>
</head>""", """/* 내 차례가 아니면 게이지·ROLL·홀짝 숨김 (자리 그대로) */
body:not(.myRoll) #gauge,body:not(.myRoll) #rollBtn,body:not(.myRoll) #oddBtn,body:not(.myRoll) #evenBtn{visibility:hidden!important;pointer-events:none!important}
/* 내 차례: 판 가운데에 작게. 바늘 중심(ROLL 가운데) = (--mx, --my), 아치 폭 = --gw */
body.myRoll{--rbw:max(60px, calc(var(--gw) * .36));--obw:max(48px, calc(var(--gw) * .25))}
body.myRoll #actions{transform:none!important;z-index:7!important}
body.myRoll #gauge{position:fixed!important;left:var(--mx)!important;top:calc(var(--my) - var(--gw) * .5)!important;bottom:auto!important;width:var(--gw)!important;transform:translateX(-50%)!important;z-index:3!important}
body.myRoll #rollBtn{position:fixed!important;left:var(--mx)!important;top:var(--my)!important;bottom:auto!important;margin:0!important;width:var(--rbw)!important;height:var(--rbw)!important;transform:translate(-50%,-50%)!important;font-size:calc(var(--rbw) * .24)!important;z-index:7!important}
body.myRoll #rollBtn:active:not(:disabled){transform:translate(-50%,-45%) scale(.96)!important}
body.myRoll #rollBtn small{display:none!important}
body.myRoll #oddBtn,body.myRoll #evenBtn{position:fixed!important;top:var(--my)!important;bottom:auto!important;width:var(--obw)!important;height:var(--obw)!important;font-size:calc(var(--obw) * .3)!important;transform:translate(-50%,-50%)!important;z-index:7!important}
body.myRoll #oddBtn,body.myRoll #evenBtn{top:calc(var(--my) + var(--obw) * .72)!important}
body.myRoll #oddBtn{left:calc(var(--mx) - var(--gw) * .42)!important}
body.myRoll #evenBtn{left:calc(var(--mx) + var(--gw) * .42)!important}
body.myRoll #oddBtn small,body.myRoll #evenBtn small{font-size:max(11px, calc(var(--obw) * .2))!important}
</style>
</head>""")

# 새 게임을 시작할 때 이전 판의 '내 차례' 표시가 남지 않게
rep("""    const imgs = await imgsPromise;
    $('select').classList.add('gone'); $('hud').classList.remove('hidden');""",
    """    const imgs = await imgsPromise;
    $('select').classList.add('gone'); $('hud').classList.remove('hidden'); document.body.classList.remove('myRoll');""")

# ---------- 10) GPT 결과검수(v411) 반영 ----------
# 1 홀드식: 손 뗄 때 바늘 위치를 먼저 저장 (isHolding=false 뒤 curX()가 늘 2를 돌려주던 옛 버그)
rep("""          if (MB.diceMode === 'hold' && isHolding) { isHolding = false; finishRoll(); }""",
    """          if (MB.diceMode === 'hold' && isHolding) { const xr = curX(); isHolding = false; finishRoll(false, undefined, xr); }""")
rep("""        const finishRoll = (useCard, exact) => {
          if (settled) return;
          settled = true;
          if (pp) { pp.classList.add('hidden'); pp.innerHTML = ''; $('gRun').classList.remove('hidden'); [b, oddB, evenB].forEach(el => el.classList.remove('hidden')); }
          const x = curX();""", """        const finishRoll = (useCard, exact, xFixed) => {
          if (settled) return;
          settled = true;
          if (pp) { pp.classList.add('hidden'); pp.innerHTML = ''; $('gRun').classList.remove('hidden'); [b, oddB, evenB].forEach(el => el.classList.remove('hidden')); }
          const x = xFixed != null ? xFixed : curX();""")
# 2 미리보기는 판정을 바꾸지 않는 계산으로 (난수·닌자 헬멧 성장값을 건드리지 않음)
rep("""    controlOutcomeAI(parity, target) {""", """    /* 미리보기 전용: 추첨·장비 성장 없이 겨눈 숫자와 확률만 */
    controlPreview(p, parity, x) {
      const vals = this.allowedValues(parity);
      let target = vals[0];
      for (const v of vals) if (Math.abs(v - x) < Math.abs(target - x)) target = v;
      const half = CONTROL.half, ratio = Math.abs(x - target) / half, hitLim = this.hitRatioFor(p);
      const pExact = this.builtin ? BUILTIN.diceHuman[ratio <= hitLim ? 'HIT' : (ratio <= CONTROL.goodRatio ? 'GOOD' : 'MISS')] : this.helmetSuccessProb(p);
      return { parity, target, pExact };
    }
    controlOutcomeAI(parity, target) {""")
rep("""          const out = this.g.controlOutcome(me, parity, x);""", """          const out = this.g.controlPreview(me, parity, x);""")
rep("""          this.arcNeedle(x); const out = this.g.controlOutcome(this.g.players[0], parity, x);""", """          this.arcNeedle(x); const out = this.g.controlPreview(this.g.players[0], parity, x);""")
# 5 겨누는 중에는 옛 2~12 표시(reach)를 안 그림 (홀짝·블록을 반영한 aimMap 하나만)
rep("""    drawReach(c) {
      const r = this.reach; if (!r) return;""", """    drawReach(c) {
      const r = this.reach; if (!r) return;
      if (this.aimMap && r.dest == null) return;""")
# 10 판 크기 계산에서 게이지·버튼 제외 (숨겨져 있거나 판 가운데에 떠 있음)
rep("""      ['gauge', 'actions', 'gLive'].forEach(id => {""", """      ['gLive'].forEach(id => { /* 게이지·버튼은 내 차례에만 판 가운데에 떠서 판 크기 계산에서 뺌 */""")

# 11) 바늘: 금색 바늘 그림 (종호 님 15:56 "코드로 대충 그리지말라고")
rep("""      h += `<line id="gArcN" x1="150" y1="150" x2="150" y2="35" stroke="#ffffff" stroke-width="6" stroke-linecap="round"/>
            <circle cx="150" cy="150" r="12" fill="#e23cc0" stroke="#ffd24a" stroke-width="3.5"/>`;""", """      const NDL = MB.ART_A && MB.ART_A.needle;
      if (ARC && NDL) {
        const nh = R + 10, nw = nh * NDL.naturalWidth / NDL.naturalHeight, hub = MB.ART_A.needleHub || .93;
        h += `<image id="gArcN" data-img="1" href="${NDL.src}" x="${(150 - nw / 2).toFixed(1)}" y="${(150 - nh * hub).toFixed(1)}" width="${nw.toFixed(1)}" height="${nh.toFixed(1)}" transform="rotate(0 150 150)"/>`;
      } else {
      h += `<line id="gArcN" x1="150" y1="150" x2="150" y2="35" stroke="#ffffff" stroke-width="6" stroke-linecap="round"/>
            <circle cx="150" cy="150" r="12" fill="#e23cc0" stroke="#ffd24a" stroke-width="3.5"/>`;
      }""")
rep("""    arcNeedle(x) { const n = $('gArcN'); if (!n) return; const p = this.arcPt(x, (this._arcR || 115) + 3); n.setAttribute('x2', p[0]); n.setAttribute('y2', p[1]); }""",
    """    arcNeedle(x) { const n = $('gArcN'); if (!n) return;
      if (n.dataset && n.dataset.img) { const a = Math.PI * (1 - (x - 2) / 10); n.setAttribute('transform', `rotate(${(90 - a * 180 / Math.PI).toFixed(2)} 150 150)`); return; }
      const p = this.arcPt(x, (this._arcR || 115) + 3); n.setAttribute('x2', p[0]); n.setAttribute('y2', p[1]); }""")

open(path, 'w', encoding='utf-8').write(s)
print('ok')
