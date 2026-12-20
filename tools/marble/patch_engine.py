"""내장형(캐릭터별 고유 능력) 엔진 패치 - marble/index.html"""
import sys
path = sys.argv[1]
s = open(path, encoding='utf-8').read()

def rep(a, b, count=1):
    global s
    n = s.count(a)
    assert n == count, (n, a[:120])
    s = s.replace(a, b)

# 1) 숫자 한곳: 내장형 공통 규칙
rep("""  /* ===== 황금카드 정의 (최대 2장 보유) ===== */
  MB.CARD_MAX = 2;""", """  /* ===== 내장형 모드 숫자 (여기만 고치면 됨) =====
     공통: 주사위 컨트롤(나 게이지 맞추면 90% · AI 50%), 무인도 탈출 80%, 상대 공격 방어 50%, 천사카드 무력화 70%, 천사카드 시작 장수
     캐릭터별 능력 확률은 MB.BI_KITS(캐릭터 정의)에 있음 */
  const BUILTIN = {
    diceHuman: { HIT: 0.90, GOOD: 0.60, MISS: 0.30 },
    diceAI: 0.50,
    island: 0.80, nullify: 0.50, tear: 0.70,
    angelCards: 2,
    magnetRange: 4,
    maxWarpsPerRoll: 1, /* 한 번 굴릴 때 원하는 곳 이동(모서리·세계여행)은 1번만 */
  };
  MB.BUILTIN = BUILTIN;

  /* ===== 황금카드 정의 (최대 2장 보유) ===== */
  MB.CARD_MAX = 2;""")

# 2) Game 생성자: 내장형 플래그, 아이템 없음, 공통 보조능력, 천사카드
rep("""      this.mapMode = opt.mapMode || 'god';
      this.tiles = MB.makeTiles();""", """      this.mapMode = opt.mapMode || 'god';
      this.builtin = Boolean(opt.builtin);
      this.tiles = MB.makeTiles();""")
rep("""        const hasClaw = pItems.includes('claw');""", """        if (this.builtin) { pItems = []; pSubs = ['nullify50', 'tearAngel70', 'island80']; }
        const hasClaw = pItems.includes('claw');""")
rep("""          cards: ['angel'], /* 황금카드 보관함 (최대 2장) · 시작 시 천사카드 1장 무료 지급 */""",
    """          cards: this.builtin ? Array.from({ length: Math.min(MB.CARD_MAX, BUILTIN.angelCards) }, () => 'angel') : ['angel'], /* 황금카드 보관함 (최대 2장) */
          kit: (this.builtin && MB.BI_KITS && MB.BI_KITS[ch]) ? MB.BI_KITS[ch] : {},
          warpsThisRoll: 0,""")

# 능력 확률 조회
rep("""    hasItem(p, itemId) { return Boolean(p && p.items && p.items.includes(itemId)); }""",
    """    hasItem(p, itemId) { return Boolean(p && p.items && p.items.includes(itemId)); }
    /* 내장형 캐릭터 능력 확률 (없으면 0) */
    kit(p, key) { return (this.builtin && p && p.kit && p.kit[key]) || 0; }""")

rep("""      await this.emit('skill', { p: 0, icon: '👼', text: '👼 전원 시작 지급! [천사카드 1장] & [홀/짝 선택권 3개] — 나·상대 모두 동일' });""",
    """      await this.emit('skill', { p: 0, icon: '👼', text: this.builtin ? `전원 시작 지급: 천사카드 ${BUILTIN.angelCards}장 · 홀짝 선택권 3개` : '👼 전원 시작 지급! [천사카드 1장] & [홀/짝 선택권 3개] — 나·상대 모두 동일' });""")

# 3) 주사위 컨트롤
rep("""    helmetSuccessProb(p) {
      /* 기본 주사위 게이지 적중 확률 70% (데니스 92%) / 헬멧류 장착 시 거의 100%(97~100%)! */
      if (!p) return 0.70;""", """    helmetSuccessProb(p) {
      /* 기본 주사위 게이지 적중 확률 70% (데니스 92%) / 헬멧류 장착 시 거의 100%(97~100%)! */
      if (!p) return 0.70;
      if (this.builtin) return p.ai ? BUILTIN.diceAI : BUILTIN.diceHuman.HIT;""")
rep("""      const pExact = baseP;
      const pickedVal = this.controlPick(vals, target, pExact);""", """      const pExact = this.builtin ? BUILTIN.diceHuman[ratio <= hitLim ? 'HIT' : (ratio <= CONTROL.goodRatio ? 'GOOD' : 'MISS')] : baseP;
      const pickedVal = this.controlPick(vals, target, pExact);""")
rep("""      const pExact = Math.min(CONTROL.pCap, CONTROL.aiExactProb);
      return { parity, target, rating: 'AI', pExact""", """      const pExact = this.builtin ? BUILTIN.diceAI : Math.min(CONTROL.pCap, CONTROL.aiExactProb);
      return { parity, target, rating: 'AI', pExact""")

# 4) 굴릴 때마다 원하는 곳 이동 횟수 초기화 + 세계여행 지나가기
rep("""        p.lineJumpedThisRoll = false; p.cornerWarpedThisRoll = false; p.ninjaWarpedThisTurn = false;
        await this.move(p, d1 + d2);
        if (this.winner) return;
        await this.arrive(p);
        if (this.winner) return;""", """        p.lineJumpedThisRoll = false; p.cornerWarpedThisRoll = false; p.ninjaWarpedThisTurn = false; p.warpsThisRoll = 0;
        await this.move(p, d1 + d2);
        if (this.winner) return;
        if (!(await this.tryTravelPass(p))) await this.arrive(p);
        if (this.winner) return;""")
rep("""            p.lineJumpedThisRoll = false; p.cornerWarpedThisRoll = false; p.ninjaWarpedThisTurn = false;
            await this.move(p, d1 + d2);
            if (!this.winner) await this.arrive(p);""", """            p.lineJumpedThisRoll = false; p.cornerWarpedThisRoll = false; p.ninjaWarpedThisTurn = false; p.warpsThisRoll = 0;
            await this.move(p, d1 + d2);
            if (!this.winner && !(await this.tryTravelPass(p))) await this.arrive(p);""")

# 5) 모서리 도착 시 원하는 곳 (캐릭터 능력)
rep("""      switch (t.kind) {
        case 'city': case 'tour': return this.land(p, t);""", """      if (isCorner && !p.pulledByMagnet) {
        const cp = p.pos === 24 ? Math.max(this.kit(p, 'cornerWarp'), this.kit(p, 'travelWarp')) : this.kit(p, 'cornerWarp');
        if (cp > 0 && this.rng() < cp) {
          const lbl = p.pos === 24 && this.kit(p, 'travelWarp') >= this.kit(p, 'cornerWarp') ? '세계여행' : '모서리 이동';
          if (await this.builtinWarp(p, lbl)) return;
          if (this.winner || !p.alive) return;
        }
      }

      switch (t.kind) {
        case 'city': case 'tour': return this.land(p, t);""")

# 6) 새 함수들: 원하는 곳 이동, 세계여행 지나가기, 같은 라인 강제 인수
rep("""    /* 슈퍼 블랙홀 증폭기 & 차원의 건틀렛 & 믹스 미라쥬 블랙홀 설치:""", """    /* [내장형] 원하는 칸으로 즉시 이동 (한 번 굴릴 때 BUILTIN.maxWarpsPerRoll번까지) */
    async builtinWarp(p, label) {
      if (this.winner || !p.alive || (p.warpsThisRoll || 0) >= BUILTIN.maxWarpsPerRoll) return false;
      const from = p.pos;
      const options = this.tiles.filter(x => x.i !== from && x.kind !== 'jail').map(x => x.i);
      await this.emit('skill', { p: p.idx, icon: '✈️', kind: 'warp', text: `[${label}] 원하는 칸으로 바로 이동할 수 있어요` });
      const pick = await this.ask(p, 'biWarp', { from, options, label });
      if (pick == null || pick < 0 || pick === from || !options.includes(pick)) return false;
      p.warpsThisRoll = (p.warpsThisRoll || 0) + 1;
      p.cornerWarpedThisRoll = true;
      if (pick < from) {
        const sal = this.salaryFor(p);
        p.money += sal; p.laps++; p.lapped = true;
        await this.emit('gain', { p: p.idx, amt: sal });
      }
      await this.emit('warp', { p: p.idx, from, to: pick, label });
      await this.teleport(p, pick);
      await this.arrive(p);
      return true;
    }

    /* [내장형] 세계여행 칸(24)을 지나가면 확률로 원하는 곳 이동 (도착은 arrive의 모서리 처리) */
    async tryTravelPass(p) {
      const pr = this.kit(p, 'travelWarp');
      if (!pr || p.pos === 24 || !(p.lastPassedTiles || []).includes(24) || this.rng() >= pr) return false;
      return this.builtinWarp(p, '세계여행');
    }

    /* [내장형] 같은 라인 땅을 살 때 확률로 상대 건물을 인수비 내고 강제 인수 */
    async tryLineTakeover(p, t) {
      const pr = this.kit(p, 'lineTakeover');
      if (!pr || this.winner || !p.alive || this.rng() >= pr) return;
      const line = new Set(this.sideOf(Math.floor(t.i / 8) * 8));
      const cands = this.tiles.filter(x => line.has(x.i) && x.owner >= 0 && !this.isAlly(p, x) && this.canAcquire(x) && p.money >= this.acquireCost(x, p))
        .sort((a, b) => this.value(b) - this.value(a));
      const x = cands[0];
      if (!x) return;
      const owner = this.players[x.owner];
      const cost = this.acquireCost(x, p);
      await this.emit('skill', { p: p.idx, icon: '🤝', kind: 'takeover', targetTile: x.i, text: `[강제 인수] ${owner.name}의 ${x.n}을(를) 인수비 ${cost}G 내고 가져와요` });
      if (await this.checkNullify(owner, p, '강제 인수')) return;
      p.money -= cost; owner.money += cost; x.owner = p.idx;
      await this.emit('acquire', { p: p.idx, tile: x.i, cost, lv: x.lv });
      await this.checkMonopolyStatus(p);
    }

    /* 슈퍼 블랙홀 증폭기 & 차원의 건틀렛 & 믹스 미라쥬 블랙홀 설치:""")

# 7) 블랙홀: 건설 시에만 (onBuild)
rep("""    async tryPlaceBlackhole(p, landmarkTile) {
      const hasGauntlet = this.hasItem(p, 'dim_gauntlet');
      const hasBH = this.hasItem(p, 'blackhole') || hasGauntlet || p.ch === 'mirage';
      if (!landmarkTile.lm || !hasBH) return;
      const prob = (this.hasItem(p, 'blackhole') || p.ch === 'mirage') ? 0.85 : 0.76;""", """    async tryPlaceBlackhole(p, landmarkTile, onBuild) {
      const hasGauntlet = this.hasItem(p, 'dim_gauntlet');
      const biBH = onBuild ? this.kit(p, 'blackholeOnBuild') : 0;
      const hasBH = this.hasItem(p, 'blackhole') || hasGauntlet || p.ch === 'mirage' || biBH > 0;
      if (!landmarkTile.lm || !hasBH) return;
      const prob = (this.hasItem(p, 'blackhole') || p.ch === 'mirage') ? 0.85 : (biBH > 0 ? biBH : 0.76);""")

# 8) 자석: 건설 시 (onBuild)
rep("""    async triggerMagnetIfAny(p, t) {
      if (!t.lm || this.winner || !p.alive) return;
      const hasMega = this.hasItem(p, 'megaphone');
      const hasMag = this.hasItem(p, 'magnet') || p.ch === 'psyche';""", """    async triggerMagnetIfAny(p, t, onBuild) {
      if (!t.lm || this.winner || !p.alive) return;
      const hasMega = this.hasItem(p, 'megaphone');
      const biMag = onBuild ? this.kit(p, 'magnetOnBuild') : 0;
      const hasMag = this.hasItem(p, 'magnet') || p.ch === 'psyche' || biMag > 0;""")
rep("""      const prob = p.ch === 'psyche' ? 0.82 : (hasMag ? 0.80 : 0.75);""",
    """      const prob = p.ch === 'psyche' ? 0.82 : (biMag > 0 && !this.hasItem(p, 'magnet') ? biMag : (hasMag ? 0.80 : 0.75));""")
rep("""        : (p.ch === 'psyche' ? '🦋 믹스 프시케 [앞뒤 4칸 자석 소환]' : '🧲 [마그네틱 코어] 앞뒤 4칸 자석 흡입');""",
    """        : (p.ch === 'psyche' ? '🦋 믹스 프시케 [앞뒤 4칸 자석 소환]' : (biMag > 0 ? '[자석] 앞뒤 4칸 끌어오기' : '🧲 [마그네틱 코어] 앞뒤 4칸 자석 흡입'));""")
# onLandmarkComplete 안의 호출만 건설 시로
rep("""      await this.tryPlaceBlackhole(p, t);
      await this.triggerMagnetIfAny(p, t);
      if (this.winner || !p.alive) return;
      /* 🥷 닌자 헬멧""", """      await this.tryPlaceBlackhole(p, t, true);
      await this.triggerMagnetIfAny(p, t, true);
      if (this.winner || !p.alive) return;
      /* 🥷 닌자 헬멧""")

# 9) 비눗방울 속박
rep("""      if (['psyche', 'mirage', 'nirvana', 'bari'].includes(owner.ch)) prob = Math.max(prob, 0.75);
      if (prob <= 0 || this.rng() >= prob) return;
      if (await this.checkNullify(victim, owner, '비눗방울 속박 공격')) return;
      const bonusToll = Math.max(30, Math.round((baseToll || this.toll(t)) * 0.30));""", """      if (['psyche', 'mirage', 'nirvana', 'bari'].includes(owner.ch)) prob = Math.max(prob, 0.75);
      prob = Math.max(prob, this.kit(owner, 'bubble'));
      if (prob <= 0 || this.rng() >= prob) return;
      if (await this.checkNullify(victim, owner, '비눗방울 속박 공격')) return;
      /* 내장형: 추가 징수 없이 다음 턴에 통행료 한 번 더 (2턴에 걸쳐 두 번) */
      const bonusToll = this.builtin ? 0 : Math.max(30, Math.round((baseToll || this.toll(t)) * 0.30));""")

# 10) 트램폴린: 내 땅 도착 시 같은 라인 아무 칸
rep("""      const hasDoc = this.hasItem(p, 'document');
      if (!hasTramp && !isPsyche && !isLeo && !hasDoc) return;

      /* 내 땅 도착 시 배수 증폭 */
      if (this.tileMultiplier(t) < 80) {""", """      const hasDoc = this.hasItem(p, 'document');
      const biTramp = this.kit(p, 'trampoline');
      if (!hasTramp && !isPsyche && !isLeo && !hasDoc && !biTramp) return;

      /* 내 땅 도착 시 배수 증폭 (내장형 트램폴린은 이동만) */
      if ((hasTramp || isPsyche || isLeo || hasDoc) && this.tileMultiplier(t) < 80) {""")
rep("""      if (!hasTramp && !isPsyche && !isLeo) return;
      const jumpProb = isPsyche ? 0.52 : 0.50;""", """      if (!hasTramp && !isPsyche && !isLeo && !biTramp) return;
      const jumpProb = isPsyche ? 0.52 : (biTramp && !hasTramp && !isLeo ? biTramp : 0.50);""")
rep("""      const tag = isPsyche ? '🦋 믹스 프시케 [라인 도약]' : (isLeo ? '⚙️ 화이트 레오나르도 [라인 이동]' : '🎪 행운의 트램폴린 발동');""",
    """      const tag = isPsyche ? '🦋 믹스 프시케 [라인 도약]' : (isLeo ? '⚙️ 화이트 레오나르도 [라인 이동]' : (biTramp && !hasTramp ? '[트램폴린]' : '🎪 행운의 트램폴린 발동'));""")

# 11) 3건 즉시 랜드마크
rep("""      else if (this.hasItem(p, 'castle')) { prob = 0.78; tag = '🏰 성주신령의 건장 발동'; }""",
    """      else if (this.hasItem(p, 'castle')) { prob = 0.78; tag = '🏰 성주신령의 건장 발동'; }
      else if (this.kit(p, 'instantLm')) { prob = this.kit(p, 'instantLm'); tag = '[3건 즉시 랜드마크]'; }""")

# 12) 같은 라인 강제 인수: 빈 땅 살 때(관광지·도시)
rep("""              p.money -= t.price; t.owner = p.idx;
              await this.emit('buy', { p: p.idx, tile: t.i, cost: t.price });
              if (p.ch === 'katrina') await this.applyKatrinaTour(p, t);
              await this.checkMonopolyStatus(p);""", """              p.money -= t.price; t.owner = p.idx;
              await this.emit('buy', { p: p.idx, tile: t.i, cost: t.price });
              if (p.ch === 'katrina') await this.applyKatrinaTour(p, t);
              await this.tryLineTakeover(p, t);
              await this.checkMonopolyStatus(p);""")
rep("""              if (t.lv === 3) {
                const upgraded = await this.tryInstantLandmarkUpgrade(p, t);
                if (!upgraded && !t.lm) await this.tryRocketInPlaceMove(p, t);
              }
              await this.checkMonopolyStatus(p);
            }
          }
        }
      } else if (this.isAlly(p, t)) {""", """              if (t.lv === 3) {
                const upgraded = await this.tryInstantLandmarkUpgrade(p, t);
                if (!upgraded && !t.lm) await this.tryRocketInPlaceMove(p, t);
              }
              if (!this.winner && p.alive) await this.tryLineTakeover(p, t);
              await this.checkMonopolyStatus(p);
            }
          }
        }
      } else if (this.isAlly(p, t)) {""")

open(path, 'w', encoding='utf-8').write(s)
print('ok')

s = open(path, encoding='utf-8').read()
rep("""      case 'train': {
        const ts = data.options.map(i => g.tiles[i]);""", """      case 'biWarp': return decide('train', data, g, p);
      case 'train': {
        const ts = data.options.map(i => g.tiles[i]);""")
rep("""          case 'train': return ui.pickTile('열차여행! 이동할 목적지를 고르세요', d.options, false);""",
    """          case 'train': return ui.pickTile('열차여행! 이동할 목적지를 고르세요', d.options, false);
          case 'biWarp': return ui.pickTile(`${d.label}: 이동할 칸을 고르세요 (건너뛰면 제자리)`, d.options, true);""")
open(path, 'w', encoding='utf-8').write(s)
print('ok2')
