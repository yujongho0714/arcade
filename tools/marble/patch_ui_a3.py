"""모두의마블 UI 개편 2차: 위쪽 플레이어 카드·정보 띠·카드 버튼 (patch_ui_a2 뒤) - 2026-12-20
종호 님: 시안 A·B·C 중 "a인데 저게 낫데?..저것도 ai같아" → GPT 재검수 후 A2(사람이 만든 공개 게임 UI 팩) 선택,
자세한 정보는 "카드 누르면 보기 (GPT 추천)".
- 그림: marble/art/ui/ (Kenney UI Pack 2.0, CC0 - LICENSE_kenney_ui_pack.txt 같이 둠)
- 카드: 플레이어 색 입체 판(1P 파랑·2P 빨강·3P 초록·4P 노랑), 얼굴·이름·돈·순위만, 내 차례는 노란 탭
- 능력·땅·홀짝·카드 같은 자세한 정보는 카드를 누르면 창으로 (기존 정보 지우지 않음, 화면에서만 접음)
- 정보 띠: '신의 손 1 / 40' (이모지 없음), 기본 규칙 글자는 숨기고 독점 경보·블랙홀만 보임
- 4명일 때 카드 버튼이 3P 카드와 겹치던 것: 왼쪽 아래 칸으로
"""
import sys
path = sys.argv[1]
s = open(path, encoding='utf-8').read()


def rep(a, b, count=1):
    global s
    n = s.count(a)
    assert n == count, (n, a[:100])
    s = s.replace(a, b)


# ---------- 1) 정보 띠 글자: 이모지 없이 짧게, 평소 규칙 글자는 숨김 ----------
rep("""      $('roundInfo').textContent = `${g.mapMode === 'water' ? '🌊 수상도시 맵' : '✋ 신의 손 맵'} · 라운드 ${Math.min(g.round + 1, g.maxRounds)} / ${g.maxRounds}`;""",
    """      { const _ri = `${g.mapMode === 'water' ? '수상도시' : '신의 손'}  ${Math.min(g.round + 1, g.maxRounds)} / ${g.maxRounds}`; if ($('roundInfo').textContent !== _ri) $('roundInfo').textContent = _ri; }""")
rep("""        $('monoAlert').textContent = `🚨 독점 경보 칸: ${names}`;""",
    """        $('monoAlert').textContent = `독점 경보: ${names}`;""")
rep("""        $('monoAlert').textContent = `🌀 블랙홀(${g.tiles[g.blackhole.tile].n})""",
    """        $('monoAlert').textContent = `블랙홀(${g.tiles[g.blackhole.tile].n})""")
rep("""        $('monoAlert').textContent = g.builtin ? '캐릭터 능력 규칙 · 아이템 없음' : '파산 & 독점: 비눗방울 · 블랙홀 · 재벌문서(x80) · 라인도약';
      }""", """        $('monoAlert').textContent = g.builtin ? '' : '파산 & 독점: 비눗방울 · 블랙홀 · 재벌문서(x80) · 라인도약';
      }
      $('topbar').classList.toggle('quiet', !$('monoAlert').textContent);""")

# ---------- 2) 카드 누르면 자세한 정보 창 ----------
rep("""        return { el, mv: el.querySelector('.mv'), rank: el.querySelector('.rank'), as: el.querySelector('.as'), ln: el.querySelector('.ln'), badges: el.querySelector('.badges') };""",
    """        el.onclick = () => this.showPlayerInfo(i);
        return { el, mv: el.querySelector('.mv'), rank: el.querySelector('.rank'), as: el.querySelector('.as'), ln: el.querySelector('.ln'), badges: el.querySelector('.badges') };""")
rep("""    lapStageText(p) {""", """    /* 플레이어 카드를 누르면: 접어 둔 자세한 정보 (아이용 짧은 말) */
    showPlayerInfo(i) {
      const g = this.g, p = g.players[i]; if (!p) return;
      const ch = MB.CHARS[p.ch] || {}, box = $('pcInfo') || (() => { const d = document.createElement('div'); d.id = 'pcInfo'; document.body.appendChild(d); d.onclick = () => d.classList.remove('on'); return d; })();
      const esc = t => String(t).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
      const rows = [];
      if (!p.alive) rows.push(['상태', '파산']);
      if (g.mode === '2v2') rows.push(['팀', p.team === 0 ? '블루팀' : '레드팀']);
      rows.push(['총재산', g.assets(p).toLocaleString('ko-KR') + ' G']);
      rows.push(['내 땅', g.owned(p).length + '곳']);
      rows.push(['바퀴', this.lapStageText(p).replace('LM가능', '랜드마크 가능')]);
      rows.push(['홀짝', (p.oddEvenUses || 0) + '회 남음']);
      rows.push(['주사위 조절', Math.round(g.helmetSuccessProb(p) * 100) + '%']);
      const SUBK = { nullify50: ['공격 막기', '반반 (50%)'], tearAngel70: ['천사카드 무력화', '자주 (70%)'], island80: ['무인도 탈출', '자주 (80%)'], double24: ['더블 나오기', '조금 더 (24%)'] };
      (p.subOpts || []).forEach(id => { if (SUBK[id]) rows.push(SUBK[id]); else if (MB.SUB_OPTS[id]) rows.push(['능력', MB.SUB_OPTS[id].name]); });
      if (p.cards && p.cards.length) rows.push(['카드', p.cards.map(k => MB.CARDS[k] ? MB.CARDS[k].name : '').join(', ') + ` (${p.cards.length}/${MB.CARD_MAX})`]);
      const cm = g.playerColorMonopolies(p).length, tc = g.playerTourCount(p);
      if (cm > 0) rows.push(['색 독점', cm + ' / 3']);
      if (tc > 0) rows.push(['관광지', tc + ' / 3']);
      if (p.loanUsed) rows.push(['대출', '썼어요']);
      if (p.jail > 0) rows.push(['무인도', p.jail + '턴']);
      if (p.bubbled) rows.push(['비눗방울', '갇혔어요']);
      if (p.ai && MB.AI_LEVELS[p.aiLv]) rows.push(['컴퓨터', MB.AI_LEVELS[p.aiLv].name]);
      box.innerHTML = `<div class="pi-card" style="--c:${MB.PCOL[i % MB.PCOL.length]}"><div class="pi-head"><img src="${ch.img || ''}" alt=""><div><b>${esc(p.name)}</b><i>${esc(ch.name || '')}</i></div></div>` +
        rows.map(([k, v]) => `<div class="pi-row"><span>${esc(k)}</span><em>${esc(v)}</em></div>`).join('') + `<div class="pi-close">눌러서 닫기</div></div>`;
      box.classList.add('on'); this._piCur = g.cur; MB.sfx && MB.sfx('click');
    }

    lapStageText(p) {""")

# ---------- 3) 그림 CSS (맨 뒤에 덧붙여 가장 나중에 적용) ----------
rep("""</style>
</head>""", """/* ===== [UI 2차] 위쪽 카드·정보 띠·카드 버튼: 공개 게임 UI 팩(Kenney, CC0) ===== */
.pcard{backdrop-filter:none!important;box-shadow:none!important;color:#fff!important;background:transparent!important;cursor:pointer;
  border-style:solid!important;border-color:transparent!important;border-width:12px 14px 16px!important;border-radius:0!important;
  border-image:url(art/ui/k_panel_blue_a01.png) 24 28 32 fill / 12px 14px 16px stretch!important;
  min-height:0!important;height:66px!important;padding:0 0 0 50px!important;transform:none!important}
#pc1{border-image-source:url(art/ui/k_panel_red_a01.png)!important}
#pc2{border-image-source:url(art/ui/k_panel_green_a01.png)!important}
#pc3{border-image-source:url(art/ui/k_panel_yellow_a01.png)!important}
.pcard.right{right:8px!important}
.pcard.active{transform:none!important;box-shadow:none!important}
.pcard.active::after{content:'내 차례';position:absolute;left:50%;transform:translateX(-50%);bottom:-34px;height:24px;line-height:16px;padding:0 4px;color:#4a3200;font-size:13px;font-weight:900;white-space:nowrap;
  border-style:solid;border-color:transparent;border-width:4px 10px;border-image:url(art/ui/k_panel_yellow_a01.png) 24 28 32 fill / 4px 10px 6px stretch;pointer-events:none}
.pcard:not(#pc0).active::after{content:'차례'}
.pcard.bot-left.active::after,.pcard.bot-right.active::after{bottom:auto;top:-30px}
.pcard.dead{filter:grayscale(.85)!important;opacity:.6!important}
.pcard .face{left:-6px!important;top:-4px!important;width:50px!important;height:50px!important;border-radius:10px!important;border:3px solid rgba(255,255,255,.92)!important;box-shadow:0 2px 0 rgba(0,0,0,.25)!important;background:#e9eef5!important}
.pcard .face::after{display:none!important}
.pcard .face img{animation:none!important}
.pcard .nm{color:#fff!important;text-shadow:0 2px 0 #20304b!important;font-size:14px!important;line-height:1.1;font-weight:900!important;flex-wrap:nowrap!important;white-space:nowrap;overflow:hidden;padding-right:30px;display:block!important;text-overflow:ellipsis}
.pcard .nm i{margin-left:4px}
.pcard .nm i{background:none!important;color:#fff!important;padding:0!important;font-size:14px!important}
.pcard .nm em{display:none!important}
.pcard .money{color:#ffd45a!important;text-shadow:0 2px 0 #20304b!important;font-size:21px!important;font-weight:900!important;line-height:1.15!important;margin-top:1px!important}
.pcard .money b{color:#ffd45a!important;font-size:13px!important}
#pc3 .money,#pc3 .money b{color:#fff!important}
.pcard .sub,.pcard .badges{display:none!important}
.pcard .rank{background:rgba(32,48,75,.55)!important;color:#fff!important;border:0!important;top:-5px!important;right:-6px!important;font-size:11px!important;box-shadow:none!important}
#topbar{background:transparent!important;box-shadow:none!important;backdrop-filter:none!important;color:#fff!important;border:0!important;border-radius:0!important;padding:4px 14px 7px!important;font-size:13px!important;font-weight:900!important;text-shadow:0 1px 0 #10182a;z-index:6}
#topbar::before{content:'';position:absolute;inset:0;z-index:-1;border-style:solid;border-color:transparent;border-width:6px 8px 8px;border-image:url(art/ui/k_panel_blue_a01.png) 24 28 32 fill / 6px 8px 8px stretch;filter:brightness(.45) saturate(.7)}
#topbar.quiet .sep,#topbar.quiet #monoAlert{display:none!important}
#monoAlert{color:#ffd45a!important}
#cardBtn{background:url(art/ui/card_pair_a01.webp) center 40%/56% no-repeat,url(art/ui/k_sq_blue_a01.png) center/100% 100% no-repeat!important;border:0!important;box-shadow:none!important;color:transparent!important;font-size:0!important}
#cardBtn small{font-size:12px!important;font-weight:900!important;color:#fff!important;position:absolute;left:0;right:0;bottom:6px;text-align:center;text-shadow:0 1px 0 #20304b}
body:has(#pc2:not(.hidden)) #cardBtn{position:fixed!important;left:8px!important;bottom:62px!important}
.pcard{width:min(181px, calc(50vw - 12px))!important}
#pcInfo{position:fixed;inset:0;z-index:60;display:none;align-items:center;justify-content:center;background:rgba(10,18,36,.45)}
#pcInfo.on{display:flex}
#pcInfo .pi-card{width:min(300px,86vw);color:#22304f;border-style:solid;border-color:transparent;border-width:14px 16px 18px;border-image:url(art/ui/k_panel_grey_a01.png) 24 28 32 fill / 14px 16px 18px stretch}
#pcInfo .pi-head{display:flex;align-items:center;gap:10px;margin-bottom:8px;padding-left:6px;border-left:6px solid var(--c)}
#pcInfo .pi-head img{width:52px;height:52px;border-radius:10px;object-fit:cover;object-position:50% 15%;background:#fff}
#pcInfo .pi-head b{display:block;font-size:17px;font-weight:900}
#pcInfo .pi-head i{font-style:normal;font-size:13px;font-weight:800;color:#4c5a78}
#pcInfo .pi-row span{white-space:nowrap}
#pcInfo .pi-row{display:flex;justify-content:space-between;gap:10px;font-size:14px;font-weight:800;padding:5px 2px;border-top:1px solid rgba(34,48,79,.12)}
#pcInfo .pi-row em{font-style:normal;color:#22304f;text-align:right}
#pcInfo .pi-close{margin-top:8px;text-align:center;font-size:12px;font-weight:800;color:#6b7690}
</style>
</head>""")

# ---------- 4) 결과 안내·말풍선 이모지 빼기, '내 차례' 배너는 카드의 노란 탭으로 대신 ----------
rep("""            if ($('gLive')) $('gLive').textContent = `🎲 결과: ${d.value}! (조준 ${d.target} · ${ok ? '정확히 적중!' : '30% 랜덤 변동'})${oeTxt}`;
            view.bubble(who, `🎲 ${d.value}!` + """, """            if ($('gLive')) $('gLive').textContent = `${d.value}칸! 목표 ${d.target} · ${ok ? '맞췄어요' : '빗나갔어요'}`;
            view.bubble(who, `${d.value}!` + """)
rep("""              : (d.helmetOn ? '👑헬멧 주컨 적중!' : (ok ? '🎯게이지 적중(70%)!' : '🎲30% 랜덤 이동!'));""",
    """              : (d.helmetOn ? '헬멧 주컨 적중!' : (ok ? '게이지 적중(70%)!' : '30% 랜덤 이동!'));""")
rep("""            if (d.p === 0) { ui.banner('내 차례', '', 1000); await sleep(300); }""",
    """            if (d.p === 0) { await sleep(300); } /* '내 차례'는 내 카드 아래 노란 탭으로 보여 줌 */""")

# ---------- 6) GPT 결과검수(v420) 반영 ----------
# 2:2 팀 이름은 카드에 남김 (AI 난이도만 숨김)
rep("""        el.style.setProperty('--c', MB.PCOL[i % MB.PCOL.length]);""",
    """        el.style.setProperty('--c', MB.PCOL[i % MB.PCOL.length]);
        if (game.mode === '2v2') el.dataset.team = p.team; else delete el.dataset.team; /* 팀전: 판 색 = 팀 색 */""")
# 사람 수를 body에 (:has 없는 브라우저도), 파산한 사람은 차례 표시 안 함, 차례가 바뀌거나 끝나면 정보 창 닫기
rep("""      this.rollBtn = $('rollBtn'); this.tipEl = $('tip');""", """      document.body.dataset.np = game.players.length;
      this.rollBtn = $('rollBtn'); this.tipEl = $('tip');""")
rep("""        c.el.classList.toggle('active', g.cur === i && !g.winner);""", """        c.el.classList.toggle('active', g.cur === i && !g.winner && p.alive);""")
rep("""      $('topbar').classList.toggle('quiet', !$('monoAlert').textContent);""", """      $('topbar').classList.toggle('quiet', !$('monoAlert').textContent);
      { const pi = $('pcInfo'); if (pi && pi.classList.contains('on') && (g.cur !== this._piCur || g.winner || this.modalOpen)) pi.classList.remove('on'); }""")
# 독점 경보와 블랙홀이 같이 있으면 둘 다
rep("""        $('monoAlert').textContent = `독점 경보: ${names}`;""",
    """        $('monoAlert').textContent = `독점 경보: ${names}` + (g.blackhole ? ` · 블랙홀(${g.tiles[g.blackhole.tile].n})` : '');""")
# CSS: 카드 버튼 사각, 꺼진 모습은 회색 판, 사람 수는 data-np, 정보 창 스크롤, 4P 노란 판 글자는 남색
rep("""body:has(#pc2:not(.hidden)) #cardBtn{position:fixed!important;left:8px!important;bottom:62px!important}""",
    """body[data-np="3"] #cardBtn,body[data-np="4"] #cardBtn{position:fixed!important;left:8px!important;bottom:62px!important}
#cardBtn{border-radius:0!important;overflow:visible!important}
#cardBtn:disabled{opacity:1!important;filter:none!important;background:url(art/ui/card_pair_a01.webp) center 40%/56% no-repeat,url(art/ui/k_panel_grey_a01.png) center/100% 100% no-repeat!important}
#cardBtn:disabled small{color:#4c5a78!important;text-shadow:none!important}
#pcInfo .pi-card{max-height:85vh;max-height:85dvh;overflow-y:auto}
#pc3 .nm,#pc3 .nm i{color:#22304f!important;text-shadow:none!important}
#hud .pcard[data-team="0"]{border-image-source:url(art/ui/k_panel_blue_a01.png)!important}
#hud .pcard[data-team="1"]{border-image-source:url(art/ui/k_panel_red_a01.png)!important}
#hud #pc3[data-team] .nm,#hud #pc3[data-team] .nm i{color:#fff!important;text-shadow:0 2px 0 #20304b!important}
#hud #pc3[data-team] .money,#hud #pc3[data-team] .money b{color:#ffd45a!important;text-shadow:0 2px 0 #20304b!important}""")
rep("""#pc3 .money,#pc3 .money b{color:#fff!important}""", """#pc3 .money,#pc3 .money b{color:#22304f!important;text-shadow:none!important}""")

# ---------- 5) 종호 님 16:58 "천찢이라는 말 말고 천사카드 무력화" ----------
for a, b in [("'천사카드 70% 무력화 (천찢)'", "'천사카드 70% 무력화'"), ("'천찢70%'", "'천사카드 무력화70%'"),
             ("& 천찢]", "& 천사카드 무력화]"), ("tag: '천찢·마블25%강탈'", "tag: '천사카드 무력화·마블25%강탈'"),
             ("공방50%·천찢70%", "공방50%·천사카드 무력화70%"), ("[천사카드 찢기 70%]", "[천사카드 무력화 70%]"), ("방어무시(카드 찢기)", "방어무시(천사카드 무력화)")]:
    rep(a, b)
assert '천찢' not in s, '천찢 남음'

open(path, 'w', encoding='utf-8').write(s)
print('ok')
