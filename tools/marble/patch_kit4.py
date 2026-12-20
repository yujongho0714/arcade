"""캐릭터 능력 4칸 (빨강 공격 · 주황 인수 · 초록 건설 · 파랑 이동/특기) - patch_chars 뒤에 실행"""
import sys, re
path = sys.argv[1]
s = open(path, encoding='utf-8').read()

def rep(a, b, count=1):
    global s
    n = s.count(a)
    assert n == count, (n, a[:120])
    s = s.replace(a, b)

BI = r"""  /* 칸 순서: [공격, 인수, 건설, 이동·특기]. items는 기존 행운아이템 효과를 그대로 쓰는 것(확률도 기존 그대로) */
  const BI = [
    { id: 'bi_moru', name: '모루', type: '밸런스', color: '#e0a030', borrow: 'katrina',
      concept: '방패를 든 꿀곰 기사. 버티면서 땅을 모아요',
      kit: { guide: 0.20, acquireDiscount: 0.30, instantLm: 0.50, angelStart: 2 },
      skills: [['길 잃은 지도', '상대가 나를 지나치거나 같은 칸에 오면 20% 확률로 내 가장 비싼 랜드마크로 보내요'],
               ['반값 계약', '상대 건물 인수비가 30% 싸요'],
               ['튼튼 공사', '땅·별장·빌딩·호텔을 한 번에 지으면 50% 확률로 바로 랜드마크'],
               ['천사의 선물', '시작할 때 천사카드 2장']] },
    { id: 'bi_neon', name: '뇌온', type: '파산', color: '#f2c230', borrow: 'dennis',
      concept: '번개 갈기 호랑이. 상대를 끌어와 파산시켜요',
      items: ['red_tag', 'crown'],
      kit: { magnetOnBuild: 0.80, tollBonus: 0.70 },
      skills: [['천둥 자석', '랜드마크를 지으면 80% 확률로 앞뒤 4칸 안의 상대를 끌어와요'],
               ['번개 딱지', '상대 건물을 인수하면 75% 확률로 바로 랜드마크 + 인수비 절반 돌려받기'],
               ['황금 왕관', '랜드마크를 지으면 건설비 40% 돌려받고 통행료 1.5배'],
               ['번개 보너스', '통행료를 받으면 70% 확률로 은행에서 20% 더']] },
    { id: 'bi_lupin', name: '루핀', type: '독점', color: '#e8743b', borrow: 'rolland',
      concept: '황금 열쇠 사막여우. 상대 땅까지 사들여 한 줄을 채워요',
      items: ['glove'],
      kit: { lineTakeover: 0.30, acquireDiscount: 0.30, buyRefund: 1, buyRefundAmt: 0.50, noSell: 0.80 },
      skills: [['강탈 장갑', '상대가 내 랜드마크에 오면 75% 확률로 가진 돈 25%를 먼저 뺏어요'],
               ['황금 열쇠', '땅을 사거나 짓거나 내 땅에 오면 30% 확률로 같은 줄 상대 건물을 강제로 사요. 인수비는 항상 30% 싸요'],
               ['알뜰 구매', '빈 땅을 사면 땅값 절반을 돌려받아요'],
               ['안 팔아요', '상대가 내 건물을 인수하려 하면 80% 확률로 막아요']] },
    { id: 'bi_tongtong', name: '통통', type: '이동', color: '#5ac8a0', borrow: 'helen',
      concept: '스프링 신발 토끼. 내 땅을 발판 삼아 뛰어다녀요',
      items: ['megaphone'],
      kit: { acquireLineMove: 0.60, buildRefund: 1, buildRefundAmt: 0.30, trampoline: 0.50 },
      skills: [['확성기', '내 랜드마크를 짓거나 도착하면 75% 확률로 같은 줄 상대를 불러와요'],
               ['인수 점프', '상대 건물을 인수하면 60% 확률로 같은 줄 아무 칸으로 뛰어가요'],
               ['착지 공사', '건물을 지으면 건설비 30% 돌려받아요'],
               ['트램폴린', '내 땅에 도착하면 50% 확률로 같은 줄 아무 칸으로 뛰어가요']] },
    { id: 'bi_monggeul', name: '몽글', type: '속박', color: '#ff7ac8', borrow: 'psyche',
      concept: '비눗방울 마법사 문어. 들어온 상대를 방울에 가둬요',
      kit: { bubble: 0.78, acquireToll: 0.60, lmMult: 1.5, tollCushion: 0.40 },
      skills: [['꼼짝 마', '내 랜드마크에 온 상대를 78% 확률로 가둬요. 다음 턴에 못 움직이고 통행료를 한 번 더 내요'],
               ['방울 계약', '상대 건물을 인수하면 60% 확률로 그 땅 통행료 2배'],
               ['무지개 탑', '랜드마크를 지으면 통행료 1.5배'],
               ['거품 쿠션', '상대 땅에서 40% 확률로 통행료 30% 덜 내요']] },
    { id: 'bi_nova', name: '노바', type: '함정', color: '#8a5cf0', borrow: 'mirage',
      concept: '별빛 망토 고양이. 길목에 블랙홀을 열어요',
      kit: { blackholeOnBuild: 0.85, acquireDiscount: 0.25, whiteMult: 2, cornerWarp: 0.20 },
      skills: [['블랙홀', '랜드마크를 지으면 85% 확률로 빈 칸에 블랙홀. 밟은 상대는 그 랜드마크로 빨려 와요'],
               ['별빛 할인', '상대 건물 인수비가 25% 싸요'],
               ['화이트홀', '블랙홀을 연 랜드마크는 통행료 2배'],
               ['별똥별', '모서리에 도착하면 20% 확률로 원하는 칸으로 날아가요']] },
    { id: 'bi_ttukttak', name: '뚝딱', type: '건설', color: '#c8783c', borrow: 'white_leonardo',
      concept: '큰 망치 비버. 순식간에 랜드마크를 올려요',
      kit: { designFee: 0.70, acquireBuild: 0.60, instantLm: 0.78, buildRefund: 0.20 },
      skills: [['설계비 청구', '랜드마크를 지으면 70% 확률로 같은 줄에 있는 상대에게 통행료 절반을 받아요'],
               ['인수 증축', '상대 건물을 인수하면 60% 확률로 한 단계 공짜로 더 지어요'],
               ['초고속 건설', '땅·별장·빌딩·호텔을 한 번에 지으면 78% 확률로 바로 랜드마크'],
               ['자재 할인', '건물을 지으면 20% 확률로 건설비 20% 돌려받아요']] },
    { id: 'bi_haram', name: '하람', type: '여행', color: '#4aa8f0', borrow: 'watson',
      concept: '나침반 하늘 탐험가. 먼 곳으로 날아가 역전해요',
      kit: { passSteal: 0.50, travelAcquire: 0.50, lmRefund: 0.40, travelWarp: 0.50 },
      skills: [['돌풍 소매치기', '상대를 지나치거나 같은 칸에 서면 50% 확률로 그 상대 돈 10%를 가져와요'],
               ['여행 인수', '날아가서 도착한 상대 땅은 인수비 반값'],
               ['하늘 정원', '랜드마크를 지으면 건설비 40% 돌려받아요'],
               ['바람 여행', '세계여행 칸을 지나가거나 도착하면 50% 확률로 원하는 칸으로 날아가요']] },
  ];
  MB.BI_SLOTS = [['공격', '#e5484d'], ['인수', '#f08c2e'], ['건설', '#3fa45b'], ['이동·특기', '#3b82f6']];"""

i = s.index("  const BI = [\n    { id: 'bi_moru'")
j = s.index("  ];\n  MB.BI_LIST = BI;")
s = s[:i] + BI + s[j + len("  ];"):]

rep("""    MB.BI_KITS[c.id] = c.kit;""", """    MB.BI_KITS[c.id] = Object.assign({ items: c.items || [] }, c.kit);""")
rep("""      skill: `[${c.skills[0][0]}] ${c.skills[0][1]}`, skill2: `[${c.skills[1][0]}] ${c.skills[1][1]}`,""",
    """      skill: c.skills.slice(0, 2).map((k, n) => `[${MB.BI_SLOTS[n][0]}·${k[0]}] ${k[1]}`).join(' / '),
      skill2: c.skills.slice(2).map((k, n) => `[${MB.BI_SLOTS[n + 2][0]}·${k[0]}] ${k[1]}`).join(' / '), skills4: c.skills,""")

# 내장형: 캐릭터가 쓰는 기존 아이템 효과
rep("""        if (this.builtin) { pItems = []; pSubs = ['nullify50', 'tearAngel70', 'island80']; }""",
    """        if (this.builtin) { pItems = ((MB.BI_KITS && MB.BI_KITS[ch] && MB.BI_KITS[ch].items) || []).slice(); pSubs = ['nullify50', 'tearAngel70', 'island80']; }""")

# 인수 직후 효과 (일반 인수 + 강제 인수 둘 다)
rep("""    async tryBuyRefund(p, t) {""", """    /* [내장형] 상대 건물을 인수한 뒤 캐릭터 효과 */
    async afterAcquireKit(p, t) {
      if (this.winner || !p.alive || t.owner !== p.idx) return;
      if (this.kit(p, 'acquireToll') && this.rng() < this.kit(p, 'acquireToll')) {
        t.bonusMult = Math.min(80, (t.bonusMult || 1) * 2);
        await this.emit('multBoost', { p: p.idx, tile: t.i, mult: this.tileMultiplier(t), text: `[방울 계약] ${t.n} 통행료 x${this.tileMultiplier(t)}` });
      }
      if (this.kit(p, 'acquireBuild') && !t.lm && t.lv < 3 && this.rng() < this.kit(p, 'acquireBuild')) {
        t.lv++;
        await this.emit('skill', { p: p.idx, icon: '🔨', kind: 'bonus', targetTile: t.i, text: `[인수 증축] ${t.n} 한 단계 공짜로 올렸어요` });
        await this.emit('build', { p: p.idx, tile: t.i, lv: t.lv });
        if (t.lv === 3) await this.tryInstantLandmarkUpgrade(p, t);
      }
      if (this.kit(p, 'acquireLineMove') && !p.lineJumpedThisRoll && this.rng() < this.kit(p, 'acquireLineMove')) {
        const sideTiles = this.sideOf(Math.floor(t.i / 8) * 8).filter(idx => idx !== t.i);
        await this.emit('skill', { p: p.idx, icon: '🐇', kind: 'warp', text: '[인수 점프] 같은 줄 원하는 칸으로 뛰어가요' });
        const pick = await this.ask(p, 'lineMove', { from: t.i, options: sideTiles });
        if (pick != null && pick >= 0 && pick !== t.i && sideTiles.includes(pick)) {
          p.lineJumpedThisRoll = true;
          await this.teleport(p, pick);
          await this.arrive(p);
        }
      }
    }

    async tryBuyRefund(p, t) {""")
rep("""      p.money -= cost; owner.money += cost; x.owner = p.idx;
      await this.emit('acquire', { p: p.idx, tile: x.i, cost, lv: x.lv });
      await this.checkMonopolyStatus(p);""", """      p.money -= cost; owner.money += cost; x.owner = p.idx;
      await this.emit('acquire', { p: p.idx, tile: x.i, cost, lv: x.lv });
      if (await this.checkMonopolyStatus(p)) return;
      if (this.hasItem(p, 'red_tag') && this.rng() < 0.75) {
        const payback = Math.round(cost * 0.50); p.money += payback;
        x.lv = MAX_LV; x.lm = true;
        await this.emit('skill', { p: p.idx, icon: '🧧', targetTile: x.i, text: `[번개 딱지] ${x.n} 바로 랜드마크 + ${payback}G 돌려받기` });
        await this.emit('build', { p: p.idx, tile: x.i, lv: MAX_LV });
        await this.onLandmarkComplete(p, x, this.stepBuildCost(x, 4));
      }
      await this.afterAcquireKit(p, x);""")
# 일반 인수 뒤
rep("""              if (await this.checkMonopolyStatus(p)) return;
              if (!t.lm) await this.offerBuild(p, t);""", """              if (await this.checkMonopolyStatus(p)) return;
              await this.afterAcquireKit(p, t);
              if (this.winner || !p.alive || p.pos !== t.i) return;
              if (!t.lm) await this.offerBuild(p, t);""")

# 안 팔아요: 상대가 내 건물 인수하려 하면 막기
rep("""        if (this.canAcquire(t)) {
          const cost = this.acquireCost(t, p);""", """        if (this.canAcquire(t) && this.kit(owner, 'noSell') && this.rng() < this.kit(owner, 'noSell')) {
          await this.emit('skill', { p: owner.idx, icon: '🪧', kind: 'block', targetTile: t.i, text: `[안 팔아요] ${t.n} 인수를 막았어요` });
          return;
        }
        if (this.canAcquire(t)) {
          const cost = this.acquireCost(t, p);""")
# 강제 인수에도 안 팔아요 적용
rep("""      if (await this.checkNullify(owner, p, '강제 인수')) return;""", """      if (await this.checkNullify(owner, p, '강제 인수')) return;
      if (this.kit(owner, 'noSell') && this.rng() < this.kit(owner, 'noSell')) {
        await this.emit('skill', { p: owner.idx, icon: '🪧', kind: 'block', targetTile: x.i, text: `[안 팔아요] ${x.n} 인수를 막았어요` });
        return;
      }""")

# 여행 인수: 원하는 칸 이동으로 도착한 땅 인수비 반값
rep("""      if (p && this.kit(p, 'acquireDiscount')) mult *= (1 - this.kit(p, 'acquireDiscount'));""",
    """      if (p && this.kit(p, 'acquireDiscount')) mult *= (1 - this.kit(p, 'acquireDiscount'));
      if (p && p.warpArrived && this.kit(p, 'travelAcquire')) mult *= (1 - this.kit(p, 'travelAcquire'));""")
rep("""      await this.emit('warp', { p: p.idx, from, to: pick, label });
      await this.teleport(p, pick);
      await this.arrive(p);
      return true;""", """      await this.emit('warp', { p: p.idx, from, to: pick, label });
      await this.teleport(p, pick);
      p.warpArrived = true;
      try { await this.arrive(p); } finally { p.warpArrived = false; }
      return true;""")

# 랜드마크 완성: 통행료 배수 · 건설비 환급 · 설계비
rep("""      await this.tryPlaceBlackhole(p, t, true);
      await this.triggerMagnetIfAny(p, t, true);""", """      if (this.kit(p, 'lmMult')) {
        t.bonusMult = Math.min(80, Math.round((t.bonusMult || 1) * this.kit(p, 'lmMult') * 10) / 10);
        await this.emit('multBoost', { p: p.idx, tile: t.i, mult: this.tileMultiplier(t), text: `[무지개 탑] ${t.lmName} 통행료 x${this.tileMultiplier(t)}` });
      }
      if (this.kit(p, 'lmRefund')) {
        const c = Math.round((paidCost || this.stepBuildCost(t, 4)) * this.kit(p, 'lmRefund'));
        p.money += c;
        await this.emit('skill', { p: p.idx, icon: '🌿', kind: 'bonus', targetTile: t.i, text: `[하늘 정원] 건설비 ${c}G 돌려받았어요` });
        await this.emit('gain', { p: p.idx, amt: c });
      }
      if (this.kit(p, 'designFee') && this.rng() < this.kit(p, 'designFee')) {
        const side = new Set(this.sideOf(Math.floor(t.i / 8) * 8));
        const targets = this.enemies(p).filter(q => side.has(q.pos) && q.alive);
        const fee = Math.round(this.toll(t) * 0.5);
        if (targets.length && fee > 0) {
          await this.emit('skill', { p: p.idx, icon: '📐', targetTile: t.i, text: `[설계비 청구] 같은 줄 상대에게 ${fee}G씩 받아요` });
          for (const q of targets) {
            if (this.winner || !q.alive) break;
            if (await this.checkNullify(q, p, '설계비 청구')) continue;
            await this.pay(q, p, fee, t.i);
          }
          if (this.winner || !p.alive) return;
        }
      }
      await this.tryPlaceBlackhole(p, t, true);
      await this.triggerMagnetIfAny(p, t, true);""")

# 돌풍 소매치기: 지나치거나 같은 칸
rep("""      /* 1. 믹스 미라쥬: 괴도의 향수 마블 25% 강탈 (지나치거나 조우 시) */""", """      if (this.kit(p, 'passSteal') && !p.pulledByMagnet) {
        for (const v of passedOrMetEnemies) {
          if (v.money <= 40 || this.rng() >= this.kit(p, 'passSteal')) continue;
          if (await this.checkNullify(v, p, '돌풍 소매치기')) continue;
          const st = Math.max(20, Math.round(v.money * 0.10));
          v.money -= st; p.money += st;
          await this.emit('skill', { p: p.idx, icon: '🌪️', targetTile: p.pos, text: `[돌풍 소매치기] ${v.name}에게서 ${st}G` });
          await this.emit('toll', { from: v.idx, to: p.idx, amt: st, tile: p.pos });
        }
      }
      /* 1. 믹스 미라쥬: 괴도의 향수 마블 25% 강탈 (지나치거나 조우 시) */""")

open(path, 'w', encoding='utf-8').write(s)
print('ok kit4')

s = open(path, encoding='utf-8').read()
rep("""          const hasGuide = this.hasItem(owner, 'guidebook') || owner.ch === 'bari' || owner.ch === 'white_leonardo';""",
    """          const hasGuide = this.hasItem(owner, 'guidebook') || owner.ch === 'bari' || owner.ch === 'white_leonardo' || this.kit(owner, 'guide') > 0;""")
rep("""          const prob = (owner.ch === 'bari' || owner.ch === 'white_leonardo') ? 0.72 : 0.65;""",
    """          const prob = (owner.ch === 'bari' || owner.ch === 'white_leonardo') ? 0.72 : (this.kit(owner, 'guide') && !this.hasItem(owner, 'guidebook') ? this.kit(owner, 'guide') : 0.65);""")
rep("""            const gTag = owner.ch === 'white_leonardo' ? '⚙️ 화이트 레오나르도 [4배 지옥가북]' : (owner.ch === 'bari' ? '🔔 바리 [역 가이드북]' : '📕 [지옥의 잘못된 가이드북]');""",
    """            const gTag = owner.ch === 'white_leonardo' ? '⚙️ 화이트 레오나르도 [4배 지옥가북]' : (owner.ch === 'bari' ? '🔔 바리 [역 가이드북]' : (this.kit(owner, 'guide') ? '[길 잃은 지도]' : '📕 [지옥의 잘못된 가이드북]'));""")
# 빨간딱지처럼 건물 지을 때도 같은 줄 강제 인수
rep("""    async tryAdvBuildPayback(p, t, paidCost) {
      if (paidCost <= 0) return;""", """    async tryAdvBuildPayback(p, t, paidCost) {
      if (paidCost <= 0) return;
      if (this.kit(p, 'lineTakeover') && t.lv > 0) await this.tryLineTakeover(p, t);""")
open(path, 'w', encoding='utf-8').write(s)
print('ok kit4b')
