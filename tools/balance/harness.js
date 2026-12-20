/* 밸런스 시뮬레이터 — 게임 페이지에 넣어 게임 규칙 코드를 그대로 돌려요 (그림·소리·애니메이션만 끔).
   가짜 시계로 setTimeout을 바로바로 실행하고, 판마다 시드를 고정한 난수(mulberry32)로 Math.random을 바꿔요.
   사용: tools/balance/run.py 가 페이지를 열고 BAL.run(...)을 불러요. */
(function(){
  function mulberry32(seed){ let a = seed >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  const Q = []; let NOW = 0, SEQ = 0; const ERR = [];
  window.setTimeout = (f, ms = 0) => { Q.push({ t: NOW + (+ms || 0), f, id: ++SEQ }); return SEQ; };
  window.clearTimeout = id => { const i = Q.findIndex(x => x.id === id); if(i >= 0) Q.splice(i, 1); };
  window.setInterval = () => 0; window.requestAnimationFrame = () => 0;
  const tick = () => new Promise(r => queueMicrotask(r));
  async function drain(done, limit = 200000){ let n = 0; while(!done() && n++ < limit){ for(let i = 0; i < 8; i++) await tick(); if(done()) break; if(!Q.length){ await tick(); if(!Q.length) break; continue; } Q.sort((a, b) => a.t - b.t || a.id - b.id); const x = Q.shift(); NOW = x.t; try{ x.f(); }catch(e){ ERR.push(String(e && e.stack || e).slice(0, 200)); } } return n < limit; }
  function seed(s){ Math.random = mulberry32(s); Q.length = 0; NOW = 0; }
  // 그림 끄기 (규칙은 그대로)
  if(window.PKSkill) PKSkill.off = true;   // 기술 연출 끔 (onhit만)
  if(window.PKL){ PKL.setMute(true); PKL.fx = () => {}; PKL.sprite = el => ({}); PKL.play = (el, an, cb) => { if(cb) cb(); return 0; }; PKL.setDir = () => {}; }
  const domStub = () => { const q = { style: {}, textContent: '', classList: { toggle(){}, add(){}, remove(){} } }; return { style: {}, querySelector: () => q, classList: q.classList, remove(){}, appendChild(){} }; };

  /* ---------------- 포켓몬 주얼 ---------------- */
  const GEM = {
    setup(){
      ['render', 'bubble', 'toast', 'popMon', 'flyGem', 'flyCard', 'paintHint', 'paintAct', 'bindBoard', 'show', 'closeModal'].forEach(f => { if(typeof window[f] === 'function') window[f] = () => {}; });
      window.openDiscard = () => { aiDiscard(G.seats[0]); after(0); };
      const origAi = window.aiTurn; GEM.origAi = origAi;
      window.aiTurn = si => { const pol = GEM.pol[si]; if(pol === 'random') return GEM.randomTurn(si); if(pol === 'coach_old') return GEM.coachOld(si); if(pol === 'coach') return GEM.coachNew(si); CFG.lv = { easy: 0, normal: 1, hard: 2 }[pol]; return origAi(si); };
    },
    coachOld(si){ // 2026-12-20 전 가이드를 그대로 따라 하는 사람 (살 수 있으면 점수 높은 것, 아니면 suggestTake)
      const s = G.seats[si], all = [1, 2, 3].flatMap(t => G.board[t]).concat(s.res).filter(Boolean), can = all.filter(c => canBuy(s, c)).sort((a, b) => b.pt - a.pt);
      if(can.length) return doBuy(si, can[0].id);
      const sug = suggestTake(s); let take = sug ? sug.take.slice() : [];
      if(!(take.length === 2 && take[0] === take[1])){ take = [...new Set(take)]; K.shuffle(TY.filter(t => G.bank[t] > 0 && !take.includes(t))).forEach(t => { if(take.length < 3) take.push(t); }); }
      if(take.length) return doTake(si, take); next(si);
    },
    coachNew(si){ // 지금 가이드(planHard)를 그대로 따라 하는 사람
      const p = planHard(si); if(p) return doPlan(si, p);
      CFG.lv = 1; return GEM.origAi(si);
    },
    randomTurn(si){ // 규칙 안에서 아무거나 (하한선)
      const s = G.seats[si], R = Math.random, all = [1, 2, 3].flatMap(t => G.board[t]).concat(s.res).filter(Boolean);
      const can = all.filter(c => canBuy(s, c)); const avail = TY.filter(t => G.bank[t] > 0);
      const opts = []; if(can.length) opts.push(() => doBuy(si, can[Math.floor(R() * can.length)].id));
      if(avail.length) opts.push(() => doTake(si, K.shuffle(avail.slice()).slice(0, Math.min(3, avail.length))));
      if(s.res.length < TV('maxReserve')){ const b = [1, 2, 3].flatMap(t => G.board[t]).filter(Boolean); if(b.length) opts.push(() => doReserve(si, b[Math.floor(R() * b.length)].id)); }
      if(!opts.length) return next(si); opts[Math.floor(R() * opts.length)]();
    },
    async game(sd, n, pols){
      seed(sd); GEM.pol = pols; CFG.n = n - 1; start(); G.seats.forEach(s => s.ai = true);
      if(G.turn === 0) window.aiTurn(0); // 사람 자리도 컴퓨터가
      // next()가 사람 자리(0)는 기다리니 대신 불러 줘요
      const origNext = window.next;
      const ok = await drain(() => G.over || G.round > 80);
      const order = G.seats.map((s, i) => ({ s, i })).sort((a, b) => b.s.pts - a.s.pts || a.s.cards.length - b.s.cards.length);
      const w = order[0].s, bt = {}; w.cards.forEach(c => bt[c.t] = (bt[c.t] || 0) + 1);
      return { seed: sd, n, pols, first: G.first, win: order[0].i, rounds: G.round, stall: !G.over, pts: G.seats.map(s => s.pts), cards: G.seats.map(s => s.cards.length), nob: G.seats.map(s => s.nob.length), winType: Object.keys(bt).sort((a, b) => bt[b] - bt[a])[0] || null };
    }
  };

  /* ---------------- 포켓몬 듀엘 ---------------- */
  const DUELH = {
    setup(){
      ['paintHUD', 'fxAt', 'floatNum', 'info', 'draw', 'show', 'clearSel'].forEach(f => { if(typeof window[f] === 'function') window[f] = () => {}; });
      window.mount = u => { u.el = domStub(); u.sp = {}; };
      window.paintUnit = () => {};
      window.DUEL_AUTO = true;
      window.finish = win => { G.over = true; DUELH.res = win ? 0 : 1; };
      const origAi = window.aiTurn;
      window.aiTurn = S => { const pol = DUELH.pol[S]; if(pol === 'random') return DUELH.randomTurn(S); if(pol === 'coach_old') return DUELH.coachOld(S); if(pol === 'coach'){ window.RUSH = -1; return DUELH.coachNew(S); } window.RUSH = pol === 'rush' ? S : -1; return origAi(S); };
      const origMake = window.makeDeck; let k = 0;
      window.makeDeck = () => { const t = DUELH.decks ? DUELH.decks[(k++) % 2] : null; if(!t) return origMake();
        const pool = K.POOL.filter(p => p.t === t || p.t === 'L'), dk = TV('deck'), pickT = (tier, n) => { const a = pool.filter(p => p.tier === tier); return Array.from({ length: n }, (_, i) => a[i % a.length]); };
        return K.shuffle(K.shuffle(pickT(1, dk[0])).concat(K.shuffle(pickT(2, dk[1])), K.shuffle(pickT(3, dk[2])), K.shuffle(pickT(4, dk[3]))).map(cardOf)); };
      const origSummon = window.summon;
      window.summon = (side, i, c, r) => { const card = G.pl[side].hand[i]; if(card){ const st = (DUELH.played[side][card.t] = (DUELH.played[side][card.t] || 0) + 1); } return origSummon(side, i, c, r); };
    },
    async coachNew(S){ // 지금 가이드(aiStep smart)를 그대로 따라 하는 사람
      for(let g = 0; g < 40 && !G.over; g++){ const st = aiStep(S, true); if(!st || st.k === 'end') break;
        if(st.k === 'sum') await summon(S, st.i, st.c, st.r); else if(st.k === 'move') await moveU(st.u, st.c, st.r); else await attack(st.u, st.t); }
      if(!G.over) endTurn();
    },
    async coachOld(S){ // 2026-12-20 전 가이드를 그대로 따라 하는 사람 (자리 0에서만)
      for(let g = 0; g < 40 && !G.over; g++){
        const me = G.pl[0], mine = G.units.filter(u => u.side === 0 && u.hp > 0);
        const atk = mine.find(u => targets(u).length && bestTarget(u)); if(atk){ await attack(atk, bestTarget(atk)); continue; }
        const ci = me.hand.map((c, i) => ({ c, i })).filter(x => x.c.cost <= me.mana).sort((a, b) => b.c.cost - a.c.cost)[0];
        if(ci && sumTiles(0).length){ const b = sumEval(ci.c)[0]; await summon(0, ci.i, b.c, b.r); continue; }
        const mv = mine.filter(u => !u.gen && moveTiles(u).length)[0]; if(mv){ const t = moveTiles(mv).sort((a, b) => fwd(0, a, b))[0]; await moveU(mv, t[0], t[1]); continue; }
        break;
      }
      if(!G.over) endTurn();
    },
    async randomTurn(S){ const R = Math.random, p = G.pl[S];
      for(let g = 0; g < 4; g++){ const ok = p.hand.map((c, i) => ({ c, i })).filter(x => x.c.cost <= p.mana); const tl = sumTiles(S); if(!ok.length || !tl.length || R() < .3) break; const x = ok[Math.floor(R() * ok.length)], t = tl[Math.floor(R() * tl.length)]; await summon(S, x.i, t[0], t[1]); if(G.over) return; }
      for(const u of G.units.filter(u => u.side === S && u.hp > 0)){ if(G.over) return; const mv = moveTiles(u); if(mv.length && R() < .7){ const m = mv[Math.floor(R() * mv.length)]; await moveU(u, m[0], m[1]); } const ts = targets(u); if(ts.length && R() < .8){ await attack(u, ts[Math.floor(R() * ts.length)]); } }
      if(!G.over) endTurn();
    },
    async game(sd, pols, decks){
      seed(sd); DUELH.pol = pols; DUELH.decks = decks || null; DUELH.res = null; DUELH.played = [{}, {}];
      window.FIRST = Math.random() < .5 ? 0 : 1; await start(); window.FIRST = null;   // 선 정하기 카드 뽑기(v409)는 사람이 눌러야 해서 시뮬에선 무작위로
      const ok = await drain(() => G.over || G.no > 120);
      return { seed: sd, pols, decks: decks || null, first: G.first, win: DUELH.res, turns: G.no, stall: !G.over, genHp: [gen(0).hp, gen(1).hp], played: DUELH.played };
    }
  };

  /* ---------------- 포켓몬 오토배틀 ---------------- */
  const TFTH = {
    setup(){ ['paint', 'banner', 'tip', 'info', 'show', 'drawBoard', 'paintBoardUnits'].forEach(f => { if(typeof window[f] === 'function') window[f] = () => {}; }); },
    coachNew(me){ // 지금 가이드(tftAdvice)를 그대로 따라 하는 사람
      for(let g = 0; g < 60; g++){ const ad = tftAdvice(me);
        if(ad.k === 'xp'){ me.gold -= TV('xpCost'); addXP(me, 4); }
        else if(ad.k === 'buy') buy(me, ad.i);
        else if(ad.k === 'roll'){ me.gold -= TV('rollCost'); me.shop.forEach(ui => { if(ui != null) G.pool[ui]++; }); rollShop(me); }
        else if(ad.k === 'place'){ const sp = freeSpot(me, baseStat(UNITS[ad.u.ui]).range > 1); me.bench[me.bench.indexOf(ad.u)] = null; ad.u.pos = sp; me.board.push(ad.u); }
        else if(ad.k === 'swap'){ const bi = me.bench.indexOf(ad.u); me.bench[bi] = ad.w; me.board.splice(me.board.indexOf(ad.w), 1); ad.u.pos = ad.w.pos; ad.w.pos = null; me.board.push(ad.u); }
        else break; }
      autoFill(me);
    },
    coachOld(me){ // 2026-12-20 전 가이드
      for(let g = 0; g < 60; g++){
        const bi = me.bench.findIndex(Boolean);
        if(bi >= 0 && me.board.length < me.lvl){ const u = me.bench[bi], sp = freeSpot(me, baseStat(UNITS[u.ui]).range > 1); me.bench[bi] = null; u.pos = sp; me.board.push(u); continue; }
        const own = new Set(owned(me).map(u => u.ui)), free = me.bench.some(x => !x);
        const dup = me.shop.findIndex(ui => ui != null && own.has(ui) && UNITS[ui].cost <= me.gold);
        if(dup >= 0 && free){ buy(me, dup); continue; }
        const cheap = me.shop.map((ui, i) => ({ ui, i })).filter(x => x.ui != null && UNITS[x.ui].cost <= me.gold).sort((a, b) => UNITS[b.ui].cost - UNITS[a.ui].cost)[0];
        if(cheap && free && owned(me).length < me.lvl + 2){ buy(me, cheap.i); continue; }
        if(me.gold >= TV('xpCost') + 10 && me.lvl < 9){ me.gold -= TV('xpCost'); addXP(me, 4); continue; }
        break; }
      autoFill(me);
    },
    async game(sd, pols){
      seed(sd); STAT = {}; await K.loadDex();
      G = { round: 0, pls: [0, 1, 2, 3].map(newPlayer), pool: {}, deadOrder: [] }; UNITS.forEach(u => G.pool[u.i] = TV('poolSize')[u.cost]);
      G.pls.forEach((p, i) => { p.ai = true; const pol = pols[i]; if(pol.startsWith('mono_')) p.forceType = pol.slice(5); if(pol === 'econ' || pol === 'reroll') p.style = pol; });
      const hpLog = [], CP = pols[0] === 'coach' || pols[0] === 'coach_old'; if(CP) G.pls[0].ai = false;
      while(G.round < 60){
        nextRound(); if(CP && G.pls[0].alive) (pols[0] === 'coach' ? TFTH.coachNew : TFTH.coachOld)(G.pls[0]);
        const alive = K.shuffle(G.pls.filter(p => p.alive)); if(alive.length <= 1) break;
        for(let i = 0; i < alive.length; i += 2){ const a = alive[i]; let b = alive[i + 1]; if(!b) b = { ...K.pick(alive.filter(p => p !== a)), ghost: true };
          const F = makeFight(a, b); while(F.t < TV('fightTime') && F.units.some(u => u.side === 0 && u.hp > 0) && F.units.some(u => u.side === 1 && u.hp > 0)) simStep(F, .1, null); settle(a, b, result(F)); }
        G.pls.filter(p => p.alive && p.hp <= 0).forEach(p => { p.alive = false; G.deadOrder.push(p); });
        if(G.pls.filter(p => p.alive).length <= 1) break;
      }
      const order = G.pls.filter(p => p.alive).sort((a, b) => b.hp - a.hp).concat(G.deadOrder.slice().reverse());
      const place = G.pls.map(p => order.indexOf(p) + 1);
      return { seed: sd, pols, place, rounds: G.round, mainT: G.pls.map(p => { const c = traitsOf(p.board); return TY.slice().sort((a, b) => c[b] - c[a])[0]; }), lvl: G.pls.map(p => p.lvl) };
    }
  };
  window.BAL = { GEM, DUEL: DUELH, TFT: TFTH, ERR, mulberry32, drain };
})();
