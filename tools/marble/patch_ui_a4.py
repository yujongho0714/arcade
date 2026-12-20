"""모두의마블 UI 3차 (patch_ui_a3 뒤) - 2026-12-20
GPT 결과검수 3(v421, 채팅 'UI 기획 검수 보고서') 반영:
1) [치명] 판 자리 계산(measureSafe)이 아래쪽 3P·4P 카드를 안 봐서 판을 가림 → 세로 화면에서 아래 카드 위쪽을 판 아래 경계로
2) 정보 창: 그 사람이 파산하거나 관전(AI에게 맡기기)이 바뀌면 닫기, 질문 창이 열리면 먼저 닫기, 질문 창·게임 끝이면 안 열림,
   정보 창이 열려 있으면 스페이스로 주사위 안 굴림, 2:2는 정보 창 색 = 팀 색
3) 독점 경보 + 블랙홀이 같이 있을 때 화이트홀 목적지도 보이게
4) 관전(AI에게 맡기기) 중엔 내 카드 탭을 '자동'으로
5) 천사카드 질문 창·방어 결과 글자 이모지 빼고 쉬운 말 (공격 이름에 붙은 이모지도 뺌), 질문 창 틀은 Kenney 패널(CC0) 재사용
6) 꺼진 카드 버튼: 회색 판 대신 파란 판을 흐리게 (카드 그림이 묻혀서)
"""
import sys
path = sys.argv[1]
s = open(path, encoding='utf-8').read()


def rep(a, b, count=1):
    global s
    n = s.count(a)
    assert n == count, (n, a[:100])
    s = s.replace(a, b)


# ---------- 1) 판 자리 계산: 아래쪽 카드도 피하기 (세로 화면) ----------
rep("""      ['topbar', 'pc0', 'pc1'].forEach(id => {
        const r = vis(id); if (!r) return;
        if (r.right > c0 && r.left < c1 && r.bottom < H * .45) top = Math.max(top, r.bottom);
      });
      ['gLive'].forEach(id => { /* 게이지·버튼은 내 차례에만 판 가운데에 떠서 판 크기 계산에서 뺌 */
        const r = vis(id); if (!r) return;
        if (r.right > c0 && r.left < c1 && r.top > H * .45) bot = Math.min(bot, r.top);
      });
      /* 가로 모드 폰처럼 HUD가 화면을 거의 다 덮으면 HUD를 무시하고 화면 전체에 맞춤 */
      if (bot - top < H * .5) { top = Math.min(top, H * .06); bot = Math.max(bot, H * .94); }""",
    """      ['topbar', 'pc0', 'pc1'].forEach(id => {
        const r = vis(id); if (!r) return;
        if (r.right > c0 && r.left < c1 && r.bottom < H * .45) top = Math.max(top, r.bottom + 8);
      });
      /* 게이지·버튼은 내 차례에만 판 가운데에 떠서 뺌. 세로 화면이면 아래 3P·4P 카드도 피함 (GPT 결과검수 3 치명) */
      (H > W ? ['gLive', 'pc2', 'pc3'] : ['gLive']).forEach(id => {
        const r = vis(id); if (!r) return;
        if (r.right > c0 && r.left < c1 && r.top > H * .45) bot = Math.min(bot, r.top - 8);
      });
      /* 가로 모드 폰처럼 HUD가 화면을 거의 다 덮으면 HUD를 무시하고 화면 전체에 맞춤 */
      if (bot - top < H * .38) { top = Math.min(top, H * .06); bot = Math.max(bot, H * .94); }""")

# ---------- 2) 정보 창 ----------
rep("""      const g = this.g, p = g.players[i]; if (!p) return;
      const ch = MB.CHARS[p.ch] || {}, box""", """      const g = this.g, p = g.players[i]; if (!p || this.modalOpen || g.winner) return;
      this._piP = i; this._piAlive = p.alive; this._piAuto = !!MB.practice.auto;
      const ch = MB.CHARS[p.ch] || {}, box""")
rep("""      box.innerHTML = `<div class="pi-card" style="--c:${MB.PCOL[i % MB.PCOL.length]}">""",
    """      box.innerHTML = `<div class="pi-card" style="--c:${g.mode === '2v2' ? MB.PCOL[p.team === 0 ? 0 : 1] : MB.PCOL[i % MB.PCOL.length]}">""")
rep("""(g.cur !== this._piCur || g.winner || this.modalOpen)) pi.classList.remove('on'); }""",
    """(g.cur !== this._piCur || g.winner || this.modalOpen || (g.players[this._piP] && g.players[this._piP].alive !== this._piAlive) || !!MB.practice.auto !== this._piAuto)) pi.classList.remove('on'); }
      document.body.classList.toggle('spect', !!MB.practice.auto || /[?&]autoplay/.test(location.search));""")
rep("""    modal(html, btns) {
      this.modalOpen = true; this.tipEl.classList.add('hidden');""", """    modal(html, btns) {
      this.modalOpen = true; this.tipEl.classList.add('hidden');
      { const pi = $('pcInfo'); if (pi) pi.classList.remove('on'); } /* 질문 창이 열리면 정보 창은 닫음 */""")
rep("""          if (e.code === 'Space' && !this.modalOpen && !e.repeat) { e.preventDefault(); pressStart(); }""",
    """          if (e.code === 'Space' && !this.modalOpen && !e.repeat && !($('pcInfo') && $('pcInfo').classList.contains('on'))) { e.preventDefault(); pressStart(); }""")

# ---------- 3) 독점 경보 + 블랙홀: 화이트홀 목적지도 ----------
rep("""        $('monoAlert').textContent = `독점 경보: ${names}` + (g.blackhole ? ` · 블랙홀(${g.tiles[g.blackhole.tile].n})` : '');""",
    """        $('monoAlert').textContent = `독점 경보: ${names}` + (g.blackhole ? ` · 블랙홀 ${g.tiles[g.blackhole.tile].n} → ${g.tiles[g.blackhole.whiteTile].lmName || g.tiles[g.blackhole.whiteTile].n}` : '');""")
rep("""        $('monoAlert').textContent = `블랙홀(${g.tiles[g.blackhole.tile].n}) → 화이트홀(${g.tiles[g.blackhole.whiteTile].lmName || g.tiles[g.blackhole.whiteTile].n}) 작동 중!`;""",
    """        $('monoAlert').textContent = `블랙홀 ${g.tiles[g.blackhole.tile].n} → ${g.tiles[g.blackhole.whiteTile].lmName || g.tiles[g.blackhole.whiteTile].n}`;""")

# ---------- 4) 관전 글자 (GPT 문구) ----------
rep("""          $('pracAutoBtn').textContent = `🤖 AI에게 맡기기: ${P.auto ? '켬 (관전 중)' : '끔'}`;""",
    """          $('pracAutoBtn').textContent = P.auto ? '직접 하기 (지금 자동 진행 중)' : 'AI에게 맡기기';""")
rep("""          this.banner(MB.practice.auto ? '🤖 AI가 내 차례를 대신 플레이해요 (관전 모드)' : '🙋 다시 내가 플레이해요', 'key', 1500);""",
    """          this.banner(MB.practice.auto ? '자동 진행: AI가 내 차례를 해요' : '이제 내가 직접 해요', 'key', 1500);""")
rep("""<button id="pracAutoBtn" title="연습: 내 차례도 AI가 대신 플레이 (관전)">🤖 AI에게 맡기기: 끔</button>""",
    """<button id="pracAutoBtn" title="내 차례도 AI가 대신 해요">AI에게 맡기기</button>""")

# ---------- 5) 천사카드 질문 창·결과 글자 ----------
rep("""  MB.PCOL = PCOL;""", """  MB.PCOL = PCOL;
  MB.noEmo = t => String(t == null ? '' : t).replace(/[\\u{1F000}-\\u{1FAFF}\\u2600-\\u27BF\\u2B00-\\u2BFF\\uFE0F\\u200D\\u20E3]/gu, '').replace(/\\s{2,}/g, ' ').trim(); /* 화면 글자에서 이모지 빼기 */""")
rep("""      return this.modal(`<div class="strip" style="background:#9a72dc"></div><h2>👼 천사카드로 방어?</h2>
        <div class="desc">${by ? by.name : '상대'}의 <b>[${d.skill}]</b> 공격! 천사카드로 1회 방어할까요?</div>`,
        [{ text: '👼 천사카드로 방어', cls: 'yes', v: true }, { text: '그냥 맞기 (카드 아끼기)', cls: 'no', v: false }]);""",
    """      const sk = MB.noEmo(d.skill).replace(/[\\[\\]]/g, '').trim();
      const tear = by && this.g.canTear(by);
      return this.modal(`<h2>천사카드를 쓸까요?</h2>
        <div class="desc">${by ? by.name : '상대'}의 <b>${sk}</b> 공격이에요.<br>천사카드로 한 번 막을 수 있어요.${tear ? '<br><small>상대가 무력화할 수도 있어요.</small>' : ''}</div>`,
        [{ text: '카드 쓰기', cls: 'yes', v: true }, { text: '아껴두기', cls: 'no', v: false }]);""")
rep("""      return this.modal(`<div class="strip" style="background:#9a72dc"></div><h2>👼 천사 카드 사용</h2>""",
    """      return this.modal(`<h2>천사카드를 쓸까요?</h2>""")
rep("""        [{ text: '천사 카드 사용 (0원)', cls: 'yes', v: true }, { text: '아껴두기 (통행료 지불)', cls: 'no', v: false }]);""",
    """        [{ text: '카드 쓰기 (0원)', cls: 'yes', v: true }, { text: '아껴두기', cls: 'no', v: false }]);""")
rep("""      if (d.hasAngel) btns.push({ text: '👼 천사카드 사용<small>통행료 0원</small>', cls: 'yes', v: 'angel' });
      if (d.hasHalf) btns.push({ text: `🎟️ 통행료 50% 할인권<small>${Math.ceil(d.toll / 2)}G만 지불</small>`, cls: 'altbtn', v: 'half' });""",
    """      if (d.hasAngel) btns.push({ text: '천사카드 쓰기<small>통행료 0원</small>', cls: 'yes', v: 'angel' });
      if (d.hasHalf) btns.push({ text: `반값 할인권 쓰기<small>${Math.ceil(d.toll / 2)}G만 내요</small>`, cls: 'altbtn', v: 'half' });""")
rep("""      return this.modal(`<div class="strip" style="background:#9a72dc"></div><h2>🃏 카드 사용</h2>""",
    """      return this.modal(`<h2>카드를 쓸까요?</h2>""")
rep("""          await this.emit('shield', { p: defender.idx, by: attacker.idx, text: `👼 천사카드 발동! ${attacker.name}의 [${skillName}] 1회 방어!` });""",
    """          await this.emit('shield', { p: defender.idx, by: attacker.idx, text: `천사카드로 ${attacker.name}의 공격을 막았어요!` });""")
rep("""        await this.emit('shield', { p: holder.idx, by: attacker.idx, text: `🛡️ 공방 50%로 ${attacker.name}의 방어무시(천사카드 무력화)를 막아냈습니다!` });""",
    """        await this.emit('shield', { p: holder.idx, by: attacker.idx, text: `${attacker.name}의 천사카드 무력화를 막았어요!` });""")
rep("""      await this.emit('cardTear', { p: holder.idx, by: attacker.idx, kind, text: `✂️ 방어무시 성공! ${holder.name}의 ${c.icon}${c.name}이(가) 찢어졌습니다!` });""",
    """      await this.emit('cardTear', { p: holder.idx, by: attacker.idx, kind, text: `${holder.name}의 ${MB.noEmo(c.name)}가 무력화됐어요!` });""")
rep("""            view.bubble(who, '🛡️ 방어!', 1300);""", """            view.bubble(who, '막았어요!', 1300);""")
# 방어 결과 띠(shield)에 다른 곳에서 오는 이모지도 빼기
rep("""            ui.shieldFx(d.text);
            ui.banner(d.text, 'skill', 1700);""", """            ui.shieldFx(MB.noEmo(d.text));
            ui.banner(MB.noEmo(d.text), 'skill', 1700);""")
rep("""            ui.banner(d.text, 'warn', 1900);
            await sleep(1500); view.resetFocus(); break;""", """            ui.banner(MB.noEmo(d.text), 'warn', 1900);
            await sleep(1500); view.resetFocus(); break;""")

# ---------- CSS ----------
rep("""#pcInfo .pi-close{margin-top:8px;text-align:center;font-size:12px;font-weight:800;color:#6b7690}""",
    """#pcInfo .pi-close{margin-top:8px;text-align:center;font-size:12px;font-weight:800;color:#6b7690}
/* [UI 3차] 관전 중엔 내 카드 탭 '자동' */
body.spect #pc0.active::after{content:'자동'!important}
/* 꺼진 카드 버튼: 파란 판을 흐리게 (회색 판에서는 흰 카드 그림이 묻힘) */
#cardBtn:disabled{background:url(art/ui/card_pair_a01.webp) center 40%/56% no-repeat,url(art/ui/k_sq_blue_a01.png) center/100% 100% no-repeat!important;filter:grayscale(.75) brightness(.92)!important}
#cardBtn:disabled small{color:#fff!important;text-shadow:0 1px 0 #20304b!important}
/* 질문 창 틀: 위쪽 카드와 같은 Kenney 패널(CC0) */
#modal{backdrop-filter:none!important}
#modal .box{background:transparent!important;border-radius:0!important;box-shadow:none!important;color:#22304f;
  border-style:solid;border-color:transparent;border-width:16px 18px 22px;border-image:url(art/ui/k_panel_grey_a01.png) 24 28 32 fill / 16px 18px 22px stretch;padding:14px 16px 10px!important}
#modal .box h2{color:#22304f;font-weight:900}
#modal .box .desc{color:#4c5a78}
#modal .box .desc small{color:#b4233a;font-size:12px}
#modal .box .rows{background:rgba(34,48,79,.07)!important}
#modal .box .btns .yes,#modal .box .btns .no{border-radius:0!important;box-shadow:none!important;background:transparent!important;font-weight:900;
  border-style:solid;border-color:transparent;border-width:8px 10px 12px;padding:4px 8px 2px!important}
#modal .box .btns .yes{color:#fff;text-shadow:0 2px 0 #20304b;border-image:url(art/ui/k_panel_blue_a01.png) 24 28 32 fill / 8px 10px 12px stretch}
#modal .box .btns .no{color:#22304f;border-image:url(art/ui/k_panel_grey_a01.png) 24 28 32 fill / 8px 10px 12px stretch;filter:brightness(.93)}
#modal .box .btns .yes small{color:#e6f0ff}
#modal .box .btns button:active:not(:disabled){transform:translateY(2px)}""")

# ---------- 7) 종호 님 선택 '시안 A 그대로 두고 줄이기' (GPT 시안 수치) + 가로 화면 ----------
rep("""#modal .box .btns button:active:not(:disabled){transform:translateY(2px)}""", """#modal .box .btns button:active:not(:disabled){transform:translateY(2px)}
/* 차례 탭은 카드 안, 얼굴 아래에 (카드 밖으로 나와 판을 가리지 않게) */
.pcard.active::after,.pcard.bot-left.active::after,.pcard.bot-right.active::after{left:-8px!important;transform:none!important;top:auto!important;bottom:-12px!important;height:18px!important;width:46px;box-sizing:border-box;line-height:12px!important;font-size:11px!important;border-width:3px 6px!important;text-align:center;padding:0!important;z-index:2}
/* 작은 세로 폰 (360x640 기준) */
@media (orientation:portrait) and (max-height:700px){
  .pcard{height:56px!important;padding-left:42px!important}
  .pcard .face{width:42px!important;height:42px!important;left:-6px!important;top:-6px!important}
  .pcard .nm,.pcard .nm i{font-size:13px!important}
  .pcard .money{font-size:18px!important}
  .pcard.bot-left,.pcard.bot-right{bottom:112px!important;height:52px!important}
  #topbar{top:68px!important}
  body[data-np="3"] #cardBtn,body[data-np="4"] #cardBtn{bottom:48px!important;width:52px!important;height:52px!important}
}
/* 가로 폰 (844x390 기준) */
@media (orientation:landscape) and (max-height:500px){
  .pcard{width:148px!important;height:52px!important;padding-left:38px!important}
  .pcard .face{width:38px!important;height:38px!important;left:-6px!important;top:-6px!important}
  .pcard .nm,.pcard .nm i{font-size:12px!important}
  .pcard .money{font-size:16px!important}
  .pcard .money b{font-size:11px!important}
  .pcard.bot-left,.pcard.bot-right{bottom:92px!important}
  #cardBtn,body[data-np="3"] #cardBtn,body[data-np="4"] #cardBtn{position:fixed!important;left:8px!important;bottom:24px!important}
}""")

# ---------- 8) 종호 님 17:26 "뭔 능력이 있는지 하나도 모르겠네 … 카드나 내장하고있는 아이템 능력을 알 수도 있어야하고" ----------
# 정보 창 맨 위에 캐릭터 능력 4칸(능력 그림 + 칸 이름 + 쉬운 설명 + 얼마나 자주), 가진 카드는 카드마다 설명
rep("""      if (p.cards && p.cards.length) rows.push(['카드', p.cards.map(k => MB.CARDS[k] ? MB.CARDS[k].name : '').join(', ') + ` (${p.cards.length}/${MB.CARD_MAX})`]);""",
    """      const cardRows = (p.cards || []).filter(k => MB.CARDS[k]).map(k => `<div class="pi-cd"><b>${esc(MB.noEmo(MB.CARDS[k].name))}</b><i>${esc(MB.noEmo(MB.CARDS[k].desc))}</i></div>`).join('');""")
rep("""      box.innerHTML = `<div class="pi-card" style="--c:${g.mode === '2v2' ? MB.PCOL[p.team === 0 ? 0 : 1] : MB.PCOL[i % MB.PCOL.length]}"><div class="pi-head"><img src="${ch.img || ''}" alt=""><div><b>${esc(p.name)}</b><i>${esc(ch.name || '')}</i></div></div>` +
        rows.map(""", """      const sk4 = (g.builtin && ch.skills4) ? `<div class="pi-sec">능력</div>` + ch.skills4.map((k, n) => `<div class="pi-sk" style="--sc:${(MB.BI_SLOTS[n] || [])[1] || '#888'}"><img src="${(ch.icons || [])[n] || ''}" alt=""><div><b><u>${esc((MB.BI_SLOTS[n] || [''])[0])}</u>${esc(k[0])}</b><i>${esc(k[1])}</i></div><em>${esc(k[2] || '')}</em></div>`).join('') : '';
      box.innerHTML = `<div class="pi-card" style="--c:${g.mode === '2v2' ? MB.PCOL[p.team === 0 ? 0 : 1] : MB.PCOL[i % MB.PCOL.length]}"><div class="pi-head"><img src="${ch.img || ''}" alt=""><div><b>${esc(p.name)}</b><i>${esc(ch.name || '')}${ch.tier ? ' · ' + esc(ch.tier) : ''}</i></div></div>` + sk4 +
        (cardRows ? `<div class="pi-sec">가진 카드 ${p.cards.length} / ${MB.CARD_MAX}</div>` + cardRows : '') + `<div class="pi-sec">모두 같은 능력 · 지금 상태</div>` +
        rows.map(""")
rep("""/* [UI 3차] 관전 중엔 내 카드 탭 '자동' */""", """#pcInfo .pi-sec{margin:10px 0 4px;font-size:12px;font-weight:900;color:#6b7690}
#pcInfo .pi-sk{display:flex;align-items:center;gap:8px;padding:5px 2px;border-top:1px solid rgba(34,48,79,.12)}
#pcInfo .pi-sk img{width:40px;height:40px;flex:none;border-radius:8px;object-fit:cover;background:#fff;box-shadow:0 0 0 2px var(--sc)}
#pcInfo .pi-sk div{flex:1;min-width:0}
#pcInfo .pi-sk b{display:block;font-size:14px;font-weight:900;color:#22304f}
#pcInfo .pi-sk b u{text-decoration:none;font-size:11px;color:#fff;background:var(--sc);padding:1px 5px;margin-right:5px;vertical-align:1px}
#pcInfo .pi-sk i,#pcInfo .pi-cd i{display:block;font-style:normal;font-size:12.5px;font-weight:700;color:#4c5a78;line-height:1.35}
#pcInfo .pi-sk em{flex:none;font-style:normal;font-size:12px;font-weight:900;color:#22304f}
#pcInfo .pi-cd{padding:5px 2px;border-top:1px solid rgba(34,48,79,.12)}
#pcInfo .pi-cd b{font-size:14px;font-weight:900;color:#22304f}
/* [UI 3차] 관전 중엔 내 카드 탭 '자동' */""")
# 처음 내 차례에 한 번: 카드를 누르면 능력이 보인다고 알려 줌
rep("""        view.reach = { from: p.pos, who: p.idx };
        try { return await ui.waitRoll(left); }""", """        view.reach = { from: p.pos, who: p.idx };
        if (!MB._piTip) { MB._piTip = 1; ui.banner('위쪽 카드를 누르면 능력이 보여요', 'key', 2600); }
        try { return await ui.waitRoll(left); }""")

# ---------- 9) GPT 사전검수(v422, 커밋 45f85bf) 반영 ----------
# 9-1 [치명] 판 자리: HUD 무시 두 번째 조건도 .38 (38~50%에서 다시 화면 전체를 쓰던 것)
rep("""      if (bot - top < H * .5) { top = 0; bot = H; }""", """      if (bot - top < H * .38) { top = 0; bot = H; }""")
# 9-2 [중요] 꾹 누르는 중에 정보 창을 열면 손을 떼도 굴리지 않고 누르기를 취소
rep("""          if (MB.diceMode === 'hold' && isHolding) { const xr = curX(); isHolding = false; finishRoll(false, undefined, xr); }""",
    """          if (MB.diceMode === 'hold' && isHolding && $('pcInfo') && $('pcInfo').classList.contains('on')) { isHolding = false; return; } /* 정보 창을 보는 중이면 누르기 취소 */
          if (MB.diceMode === 'hold' && isHolding) { const xr = curX(); isHolding = false; finishRoll(false, undefined, xr); }""")
# 9-3 [중요] 능력 설명의 '친구' → '상대' (2:2에서 같은 팀은 대상이 아님)
rep("""  MB.BI_LIST = BI;""", """  BI.forEach(c => c.skills.forEach(k => { k[1] = k[1].replace(/친구/g, '상대'); }));
  MB.BI_LIST = BI;""")
# 9-4 천사카드 질문: 공격 이름 대신 무슨 일이 생기는지 짧게 (GPT 문구)
rep("""      const sk = MB.noEmo(d.skill).replace(/[\\[\\]]/g, '').trim();
      const tear = by && this.g.canTear(by);
      return this.modal(`<h2>천사카드를 쓸까요?</h2>
        <div class="desc">${by ? by.name : '상대'}의 <b>${sk}</b> 공격이에요.<br>천사카드로 한 번 막을 수 있어요.${tear ? '<br><small>상대가 무력화할 수도 있어요.</small>' : ''}</div>`,""",
    """      const tear = by && this.g.canTear(by);
      return this.modal(`<h2>천사카드를 쓸까요?</h2>
        <div class="desc">${MB.attackLine(by ? by.name : '상대', d.skill)}${tear ? '<br><small>상대가 카드를 무력화할 수 있어요.</small>' : ''}</div>`,""")
rep("""  MB.PCOL = PCOL;""", """  MB.PCOL = PCOL;
  /* 이름 뒤 '이/가' (받침 있으면 '이') */
  MB.josaIGa = n => { const ch = String(n).trim().slice(-1), c = ch.charCodeAt(0);
    if (c >= 0xAC00 && c <= 0xD7A3) return (c - 0xAC00) % 28 ? '이' : '가';
    if (/[0-9]/.test(ch)) return '013678'.includes(ch) ? '이' : '가';
    return '가'; };
  /* 공격 이름(예: '이안 올림픽 자석 호출') → 아이가 알아듣는 한 줄 */
  MB.attackLine = (name, skill) => { const k = String(skill || ''), w = name + MB.josaIGa(name);
    if (/블랙홀/.test(k)) return '블랙홀이 나를 빨아들여요.';
    if (/물줄기|수류/.test(k)) return '물줄기가 나를 밀어내요.';
    if (/자석|흡입|호출|확성기|마그네틱/.test(k)) return w + ' 나를 자기 칸으로 끌어와요.';
    if (/강탈|기부|소매치기|향수|글러브/.test(k)) return w + ' 내 돈을 가져가려 해요.';
    if (/인수/.test(k)) return w + ' 내 땅을 억지로 사려 해요.';
    if (/매각/.test(k)) return w + ' 내 땅을 팔게 하려 해요.';
    if (/체인지/.test(k)) return w + ' 내 땅을 바꿔 가려 해요.';
    if (/정전/.test(k)) return w + ' 내 땅 통행료를 끄려 해요.';
    if (/가이드북|가북|지도/.test(k)) return w + ' 나를 다른 칸으로 보내요.';
    if (/설계비/.test(k)) return w + ' 설계비를 받으려 해요.';
    if (/방울|속박/.test(k)) return w + ' 나를 방울에 가두려 해요.';
    return w + ' 나를 공격해요.'; };""")
# 9-5 통행료 카드: 무력화될 수 있으니 '성공하면'
rep("""      if (d.hasAngel) btns.push({ text: '천사카드 쓰기<small>통행료 0원</small>', cls: 'yes', v: 'angel' });
      if (d.hasHalf) btns.push({ text: `반값 할인권 쓰기<small>${Math.ceil(d.toll / 2)}G만 내요</small>`, cls: 'altbtn', v: 'half' });
      btns.push({ text: '아껴두기 (통행료 지불)', cls: 'no', v: null });""",
    """      if (d.hasAngel) btns.push({ text: '천사카드 쓰기<small>성공하면 0G</small>', cls: 'yes', v: 'angel' });
      if (d.hasHalf) btns.push({ text: `반값 할인권<small>성공하면 ${Math.ceil(d.toll / 2)}G</small>`, cls: 'altbtn', v: 'half' });
      btns.push({ text: `그냥 ${d.toll}G 내기`, cls: 'no', v: null });""")
rep("""      return this.modal(`<h2>카드를 쓸까요?</h2>
        <div class="desc">${t.n}의 통행료 <b>${d.toll}G</b>를 카드로 줄일까요?</div>""",
    """      const _ow = this.g.players[t.owner], _tear = _ow && this.g.canTear(_ow);
      return this.modal(`<h2>통행료 ${d.toll}G</h2>
        <div class="desc">${t.n} 통행료를 카드로 줄일까요?${_tear ? `<br><small>카드가 막히면 ${d.toll}G를 내요.</small>` : ''}</div>""")
rep("""        [{ text: '카드 쓰기 (0원)', cls: 'yes', v: true }, { text: '아껴두기', cls: 'no', v: false }]);""",
    """        [{ text: '천사카드 쓰기<small>성공하면 0G</small>', cls: 'yes', v: true }, { text: `그냥 ${toll}G 내기`, cls: 'no', v: false }]);""")
# 9-6 정보 창: 순서(능력 → 카드 → 장착 아이템 → 모두 같은 능력 → 지금 상태), 카드 설명은 아이 말, 닫기 단추 위에 고정
rep("""      const cardRows = (p.cards || []).filter(k => MB.CARDS[k]).map(k => `<div class="pi-cd"><b>${esc(MB.noEmo(MB.CARDS[k].name))}</b><i>${esc(MB.noEmo(MB.CARDS[k].desc))}</i></div>`).join('');""",
    """      const KID = { angel: '공격이나 통행료를 한 번 막아요. 상대가 무력화할 수도 있어요.', toll50: '통행료를 한 번 반만 내요. 상대가 무력화할 수도 있어요.', travel: '내 차례에 가고 싶은 칸으로 가요.', escape: '무인도에서 바로 나와요.', citychg: '내 땅과 상대 땅을 바꿔요. 랜드마크는 안 돼요.', forcesale: '상대 땅 하나를 팔게 해요. 랜드마크는 안 돼요.', blackout: '상대 땅 하나의 통행료를 한 번 없애요.' };
      const cardRows = (p.cards || []).filter(k => MB.CARDS[k]).map(k => `<div class="pi-cd"><b>${esc(MB.noEmo(MB.CARDS[k].name))}</b><i>${esc(KID[k] || MB.noEmo(MB.CARDS[k].desc))}</i></div>`).join('');
      const itemRows = (!g.builtin && p.items) ? p.items.filter(id => MB.ITEMS[id]).map(id => `<div class="pi-cd"><b>${esc(MB.noEmo(MB.ITEMS[id].name))}</b><i>${esc(MB.noEmo(MB.ITEMS[id].desc))}</i></div>`).join('') : '';""")
rep("""        (cardRows ? `<div class="pi-sec">가진 카드 ${p.cards.length} / ${MB.CARD_MAX}</div>` + cardRows : '') + `<div class="pi-sec">모두 같은 능력 · 지금 상태</div>` +
        rows.map(([k, v]) => `<div class="pi-row"><span>${esc(k)}</span><em>${esc(v)}</em></div>`).join('') + `<div class="pi-close">눌러서 닫기</div></div>`;""",
    """        `<div class="pi-sec">가진 카드 ${(p.cards || []).length} / ${MB.CARD_MAX}</div>` + (cardRows || '<div class="pi-cd"><i>아직 없어요</i></div>') +
        (itemRows ? `<div class="pi-sec">장착 아이템</div>` + itemRows : '') +
        `<div class="pi-sec">모두 같은 능력</div>` + rows.filter(r => COMMON.has(r[0])).map(([k, v]) => `<div class="pi-row"><span>${esc(k)}</span><em>${esc(v)}</em></div>`).join('') +
        `<div class="pi-sec">지금 상태</div>` + rows.filter(r => !COMMON.has(r[0])).map(([k, v]) => `<div class="pi-row"><span>${esc(k)}</span><em>${esc(v)}</em></div>`).join('') + `</div>`;""")
rep("""      const sk4 = (g.builtin && ch.skills4)""", """      const COMMON = new Set(['주사위 조절', '공격 막기', '천사카드 무력화', '무인도 탈출', '더블 나오기', '능력']);
      const sk4 = (g.builtin && ch.skills4)""")
rep("""<div class="pi-card" style="--c:${g.mode === '2v2' ? MB.PCOL[p.team === 0 ? 0 : 1] : MB.PCOL[i % MB.PCOL.length]}"><div class="pi-head">""",
    """<div class="pi-card" style="--c:${g.mode === '2v2' ? MB.PCOL[p.team === 0 ? 0 : 1] : MB.PCOL[i % MB.PCOL.length]}"><div class="pi-x">닫기</div><div class="pi-head">""")
rep("""        if (!MB._piTip) { MB._piTip = 1; ui.banner('위쪽 카드를 누르면 능력이 보여요', 'key', 2600); }""",
    """        if (!MB._piTip) { MB._piTip = 1; ui.banner('캐릭터 얼굴을 누르면 능력을 볼 수 있어요', 'key', 2600); }""")
# 9-7 질문 창 규격 (GPT): 너비·버튼 높이·세로 배열·altbtn·꺼진 단추·긴 줄
rep("""#modal .box .btns button:active:not(:disabled){transform:translateY(2px)}""", """#modal .box .btns button:active:not(:disabled){transform:translateY(2px)}
#modal .box{width:min(420px,94vw)!important;max-height:88vh!important;max-height:88dvh!important;overflow-y:auto!important}
#modal .box .strip{height:4px!important;margin:-4px 0 10px!important}
#modal .box .btns{gap:8px!important}
#modal .box .btns button{min-height:48px;font-size:15px!important;font-weight:800!important}
#modal .box .btns button:has(small){min-height:58px}
#modal .box .btns button small{font-size:12px!important;line-height:1.35!important}
#modal .box .btns.col{flex-direction:column!important}
#modal .box .btns:not(.col) .yes{flex:1.7!important}
#modal .box .btns.col button{width:100%!important;flex:0 0 auto!important}
#modal .box .btns .altbtn{border-radius:0!important;box-shadow:none!important;background:transparent!important;color:#4a3200!important;text-shadow:none!important;
  border-style:solid;border-color:transparent;border-width:8px 10px 12px;padding:4px 8px 2px!important;border-image:url(art/ui/k_panel_yellow_a01.png) 24 28 32 fill / 8px 10px 12px stretch}
#modal .box .btns button:disabled{opacity:1!important;filter:none!important;color:#6b7690!important;text-shadow:none!important;border-image:url(art/ui/k_panel_grey_a01.png) 24 28 32 fill / 8px 10px 12px stretch!important;box-shadow:none!important}
#modal .box .rows div span:first-child{max-width:48%;white-space:normal}
#modal .box .rows div span:last-child{min-width:0;overflow-wrap:anywhere;text-align:right}
#pcInfo .pi-card{width:min(344px,94vw)!important;max-height:88vh;max-height:88dvh;position:relative}
#pcInfo .pi-x{position:sticky;top:-4px;float:right;z-index:2;min-width:60px;height:40px;line-height:26px;text-align:center;font-size:14px;font-weight:900;color:#fff;text-shadow:0 1px 0 #20304b;cursor:pointer;
  border-style:solid;border-color:transparent;border-width:6px 8px 8px;border-image:url(art/ui/k_panel_blue_a01.png) 24 28 32 fill / 6px 8px 8px stretch;margin:-4px -4px 0 6px}
#pcInfo .pi-sk img{width:42px!important;height:42px!important}
#pcInfo .pi-sk b{font-size:15px!important}
#pcInfo .pi-sk i,#pcInfo .pi-cd i{font-size:13px!important;line-height:1.4!important;word-break:keep-all;overflow-wrap:anywhere}
#pcInfo .pi-sk{gap:8px;padding:6px 2px}""")

rep("""        <div class="desc">${t.n}의 통행료 <b>${toll}G</b>를 천사 카드로 완전 면제받을까요?</div>""", """        <div class="desc">${t.n} 통행료 <b>${toll}G</b>를 천사카드로 막을까요?</div>""")

# 9-8 모든 질문 창 글자에서 이모지 빼기 (창 틀을 바꾼 김에 같이, GPT 일반 지적)
rep("""        box.innerHTML = html + `<div class="btns${btns.length > 2 ? ' col' : ''}">${btns.map((b, i) => `<button class="${b.cls}" data-i="${i}"${b.dis ? ' disabled' : ''}>${b.text}</button>`).join('')}</div>`;""",
    """        box.innerHTML = MB.noEmo(html) + `<div class="btns${btns.length > 2 ? ' col' : ''}">${btns.map((b, i) => `<button class="${b.cls}" data-i="${i}"${b.dis ? ' disabled' : ''}>${MB.noEmo(b.text)}</button>`).join('')}</div>`;""")

# ---------- 10) GPT 결과검수(v422, e19446d) 반영 ----------
# 10-1 강제 기부(땅을 가져감)·배수 강탈(통행료 배수)을 돈 강탈보다 먼저
rep("""    if (/강탈|기부|소매치기|향수|글러브/.test(k)) return w + ' 내 돈을 가져가려 해요.';""",
    """    if (/배수/.test(k)) return w + ' 내 땅의 통행료 배수를 가져가려 해요.';
    if (/기부/.test(k)) return w + ' 내 땅 하나를 가져가려 해요.';
    if (/강탈|소매치기|향수|글러브/.test(k)) return w + ' 내 돈을 가져가려 해요.';""")
# 10-2 통행료 카드 창: 위에 금액이 있으니 '청구 통행료' 줄은 뺌
rep("""        <div class="desc">${t.n} 통행료를 카드로 줄일까요?${_tear ? `<br><small>카드가 막히면 ${d.toll}G를 내요.</small>` : ''}</div>
        <div class="rows"><div><span>청구 통행료</span><span>${d.toll}G</span></div></div>`, btns);""",
    """        <div class="desc">${t.n} 통행료를 카드로 줄일까요?${_tear ? `<br><small>카드가 막히면 ${d.toll}G를 내요.</small>` : ''}</div>`, btns);""")
# 10-3 매각 창도 이모지 빼기
rep("""        box.innerHTML = `<div class="strip" style="background:#e24a5e"></div>
          <h2>자금 부족 · 매각할 땅 선택</h2>""", """        box.innerHTML = `<h2>돈이 모자라요 · 팔 땅 고르기</h2>""")
# 10-4 결과 제목: 끝난 이유와 상관없이 '승리했어요!' / '아쉽게 졌어요'
rep("""<h2>${meWin ? '🏆 파산/독점 승리!' : '패배...'}</h2>""", """<h2>${meWin ? '승리했어요!' : '아쉽게 졌어요'}</h2>""")
# 10-5 꾹 누르는 중에 정보 창을 열었으면(열고 바로 닫았어도) 손 뗄 때 굴리지 않음
rep("""          if (MB.diceMode === 'hold') { if (!isHolding) { isHolding = true; holdStart = MB.gnow(); } }""",
    """          if (MB.diceMode === 'hold') { if (!isHolding) { isHolding = true; holdStart = MB.gnow(); MB._holdT = performance.now(); } }""")
rep("""          if (MB.diceMode === 'hold' && isHolding && $('pcInfo') && $('pcInfo').classList.contains('on')) { isHolding = false; return; } /* 정보 창을 보는 중이면 누르기 취소 */""",
    """          if (MB.diceMode === 'hold' && isHolding && MB._piT && MB._piT > (MB._holdT || 0)) { isHolding = false; return; } /* 누르는 중에 정보 창을 열었으면 누르기 취소 */""")
rep("""      this._piP = i; this._piAlive = p.alive; this._piAuto = !!MB.practice.auto;""",
    """      this._piP = i; this._piAlive = p.alive; this._piAuto = !!MB.practice.auto; MB._piT = performance.now();""")
# 10-6 '모두 같은 능력' → '기본 능력' (컴퓨터는 주사위 조절이 달라서)
rep("""        `<div class="pi-sec">모두 같은 능력</div>`""", """        `<div class="pi-sec">기본 능력</div>`""")
# 10-7 긴 단추 글자가 있으면 세로 배열 (단어 중간 줄바꿈 막기)
rep("""        box.innerHTML = MB.noEmo(html) + `<div class="btns${btns.length > 2 ? ' col' : ''}">""",
    """        const _long = btns.some(b => String(b.text).replace(/<small>.*?<\\/small>/g, '').replace(/<[^>]+>/g, '').length > 12);
        box.innerHTML = MB.noEmo(html) + `<div class="btns${btns.length > 2 || _long ? ' col' : ''}">""")
rep("""#pcInfo .pi-sk{gap:8px;padding:6px 2px}""", """#pcInfo .pi-sk{gap:8px;padding:6px 2px}
#pcInfo .pi-x{height:48px!important;line-height:34px!important}
#modal .box .btns button{word-break:keep-all}
#modal .box .btns button small{display:block}
#modal .box .strip{display:none!important}
#modal .box .sell-item{min-height:48px;border-radius:0!important}
@media (orientation:landscape) and (max-height:500px){
  #modal .box{padding:6px 12px 6px!important;border-width:12px 14px 16px!important}
  #modal .box h2{font-size:19px!important}
  #modal .box .desc{margin-bottom:8px!important}
  #modal .box .btns button:has(small){min-height:52px}
}""")

assert '👼 천사카드로 방어' not in s
open(path, 'w', encoding='utf-8').write(s)
print('ok')
