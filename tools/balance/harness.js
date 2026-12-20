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
  if(window.PKL){ PKL.setMute(true); PKL.fx = () => {}; PKL.sprite = el => ({}); PKL.play = (el, an, cb) => { if(cb) cb(); return 0; }; PKL.setDir = () => {}; }
  const domStub = () => { const q = { style: {}, textContent: '', classList: { toggle(){}, add(){}, remove(){} } }; return { style: {}, querySelector: () => q, classList: q.classList, remove(){}, appendChild(){} }; };

  /* ---------------- 포켓몬 주얼 ---------------- */
  const GEM = {
    setup(){
      ['render', 'bubble', 'toast', 'popMon', 'flyGem', 'flyCard', 'paintHint', 'paintAct', 'bindBoard', 'show', 'closeModal'].forEach(f => { if(typeof window[f] === 'function') window[f] = () => {}; });
      window.openDiscard = () => { aiDiscard(G.seats[0]); after(0); };
      const origAi = window.aiTurn;
      window.aiTurn = si => { const pol = GEM.pol[si]; if(pol === 'random') return GEM.randomTurn(si); CFG.lv = { easy: 0, normal: 1, hard: 2 }[pol]; return origAi(si); };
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
      window.aiTurn = S => { const pol = DUELH.pol[S]; if(pol === 'random') return DUELH.randomTurn(S); window.RUSH = pol === 'rush' ? S : -1; return origAi(S); };
      const origMake = window.makeDeck; let k = 0;
      window.makeDeck = () => { const t = DUELH.decks ? DUELH.decks[(k++) % 2] : null; if(!t) return origMake();
        const pool = K.POOL.filter(p => p.t === t || p.t === 'L'), dk = TV('deck'), pickT = (tier, n) => { const a = pool.filter(p => p.tier === tier); return Array.from({ length: n }, (_, i) => a[i % a.length]); };
        return K.shuffle(K.shuffle(pickT(1, dk[0])).concat(K.shuffle(pickT(2, dk[1])), K.shuffle(pickT(3, dk[2])), K.shuffle(pickT(4, dk[3]))).map(cardOf)); };
      const origSummon = window.summon;
      window.summon = (side, i, c, r) => { const card = G.pl[side].hand[i]; if(card){ const st = (DUELH.played[side][card.t] = (DUELH.played[side][card.t] || 0) + 1); } return origSummon(side, i, c, r); };
    },
    async randomTurn(S){ const R = Math.random, p = G.pl[S];
      for(let g = 0; g < 4; g++){ const ok = p.hand.map((c, i) => ({ c, i })).filter(x => x.c.cost <= p.mana); const tl = sumTiles(S); if(!ok.length || !tl.length || R() < .3) break; const x = ok[Math.floor(R() * ok.length)], t = tl[Math.floor(R() * tl.length)]; await summon(S, x.i, t[0], t[1]); if(G.over) return; }
      for(const u of G.units.filter(u => u.side === S && u.hp > 0)){ if(G.over) return; const mv = moveTiles(u); if(mv.length && R() < .7){ const m = mv[Math.floor(R() * mv.length)]; await moveU(u, m[0], m[1]); } const ts = targets(u); if(ts.length && R() < .8){ await attack(u, ts[Math.floor(R() * ts.length)]); } }
      if(!G.over) endTurn();
    },
    async game(sd, pols, decks){
      seed(sd); DUELH.pol = pols; DUELH.decks = decks || null; DUELH.res = null; DUELH.played = [{}, {}];
      await start(); const ok = await drain(() => G.over || G.no > 120);
      return { seed: sd, pols, decks: decks || null, first: G.first, win: DUELH.res, turns: G.no, stall: !G.over, genHp: [gen(0).hp, gen(1).hp], played: DUELH.played };
    }
  };

  /* ---------------- 포켓몬 오토배틀 ---------------- */
  const TFTH = {
    setup(){ ['paint', 'banner', 'tip', 'info', 'show', 'drawBoard', 'paintBoardUnits'].forEach(f => { if(typeof window[f] === 'function') window[f] = () => {}; }); },
    async game(sd, pols){
      seed(sd); STAT = {}; await K.loadDex();
      G = { round: 0, pls: [0, 1, 2, 3].map(newPlayer), pool: {}, deadOrder: [] }; UNITS.forEach(u => G.pool[u.i] = TV('poolSize')[u.cost]);
      G.pls.forEach((p, i) => { p.ai = true; const pol = pols[i]; if(pol.startsWith('mono_')) p.forceType = pol.slice(5); if(pol === 'econ' || pol === 'reroll') p.style = pol; });
      const hpLog = [];
      while(G.round < 60){
        nextRound();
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
