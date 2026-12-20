"""내장형 캐릭터 8명 + 두 번째 스킬 훅 - marble/index.html (patch_engine.py 뒤에 실행)"""
import sys
path = sys.argv[1]
s = open(path, encoding='utf-8').read()

def rep(a, b, count=1):
    global s
    n = s.count(a)
    assert n == count, (n, a[:120])
    s = s.replace(a, b)

# 캐릭터 정의: 숫자는 kit 한곳. 그림은 제미나이로 새로 그릴 때까지 임시로 기존 그림을 빌려 씀(borrow)
CHARS = r"""
/* ===== 내장형 캐릭터 (아이템 없음, 캐릭터마다 고유 능력 2개) =====
   kit 숫자만 고치면 확률이 바뀜. desc는 화면 설명. borrow는 새 그림 전 임시 그림 */
(function (MB) {
  const BI = [
    { id: 'bi_moru', name: '모루', type: '밸런스', color: '#e0a030', borrow: 'katrina',
      concept: '방패를 든 꿀곰 기사. 버티면서 땅을 모아요',
      kit: { angelStart: 2, instantLm: 0.50 },
      skills: [['천사의 선물', '시작할 때 천사카드를 2장 받아요'], ['튼튼 공사', '땅·별장·호텔을 한 번에 지으면 50% 확률로 바로 랜드마크가 돼요']] },
    { id: 'bi_neon', name: '뇌온', type: '파산', color: '#f2c230', borrow: 'dennis',
      concept: '번개 갈기 호랑이. 상대를 끌어와 파산시켜요',
      kit: { magnetOnBuild: 0.80, tollBonus: 0.70 },
      skills: [['천둥 자석', '랜드마크를 지으면 80% 확률로 앞뒤 4칸 안의 상대를 끌어와요'], ['번개 보너스', '통행료를 받으면 70% 확률로 은행에서 20%를 더 받아요']] },
    { id: 'bi_lupin', name: '루핀', type: '독점', color: '#e8743b', borrow: 'rolland',
      concept: '황금 열쇠 사막여우. 상대 땅까지 사들여 한 줄을 채워요',
      kit: { lineTakeover: 0.30, buyRefund: 1, acquireDiscount: 0.50 },
      skills: [['황금 열쇠', '땅을 사거나 내 땅에 오면 30% 확률로 같은 줄 상대 건물 1개를 인수비 내고 강제로 사요'], ['알뜰 구매', '빈 땅을 사면 땅값 20%를 돌려받고, 상대 건물 인수비는 반값이에요']] },
    { id: 'bi_tongtong', name: '통통', type: '이동', color: '#5ac8a0', borrow: 'helen',
      concept: '스프링 신발 토끼. 내 땅을 발판 삼아 뛰어다녀요',
      kit: { trampoline: 0.50, homeCash: 1, homeCashAmt: 0.40 },
      skills: [['트램폴린', '내 땅에 도착하면 50% 확률로 같은 줄 아무 칸으로 뛰어가요'], ['당근 배달', '내 땅에 도착하면 월급의 40%를 받아요']] },
    { id: 'bi_monggeul', name: '몽글', type: '속박', color: '#ff7ac8', borrow: 'psyche',
      concept: '비눗방울 마법사 문어. 들어온 상대를 방울에 가둬요',
      kit: { bubble: 0.78, tollCushion: 0.40 },
      skills: [['꼼짝 마', '내 랜드마크에 온 상대를 78% 확률로 가둬요. 다음 턴에 못 움직이고 통행료를 한 번 더 내요'], ['거품 쿠션', '상대 땅에서 40% 확률로 통행료를 30% 덜 내요']] },
    { id: 'bi_nova', name: '노바', type: '함정', color: '#8a5cf0', borrow: 'mirage',
      concept: '별빛 망토 고양이. 길목에 블랙홀을 열어요',
      kit: { blackholeOnBuild: 0.85, whiteMult: 1.5 },
      skills: [['블랙홀', '랜드마크를 지으면 85% 확률로 빈 칸에 블랙홀을 열어요. 밟은 상대는 그 랜드마크로 빨려 와요'], ['화이트홀', '블랙홀을 연 랜드마크는 통행료가 1.5배가 돼요']] },
    { id: 'bi_ttukttak', name: '뚝딱', type: '건설', color: '#c8783c', borrow: 'white_leonardo',
      concept: '큰 망치 비버. 순식간에 랜드마크를 올려요',
      kit: { instantLm: 0.78, buildRefund: 0.10 },
      skills: [['초고속 건설', '땅·별장·호텔을 한 번에 지으면 78% 확률로 바로 랜드마크가 돼요'], ['자재 할인', '건물을 지으면 10% 확률로 건설비 20%를 돌려받아요']] },
    { id: 'bi_haram', name: '하람', type: '여행', color: '#4aa8f0', borrow: 'watson',
      concept: '나침반 하늘 탐험가. 먼 곳으로 날아가 역전해요',
      kit: { travelWarp: 0.50, cornerWarp: 0.20 },
      skills: [['바람 여행', '세계여행 칸을 지나가거나 도착하면 50% 확률로 원하는 칸으로 날아가요'], ['기적의 나침반', '모서리에 도착하면 20% 확률로 원하는 칸으로 날아가요']] },
  ];
  MB.BI_LIST = BI;
  MB.BI_KITS = {};
  BI.forEach(c => {
    MB.BI_KITS[c.id] = c.kit;
    const base = MB.CHARS[c.borrow] || Object.values(MB.CHARS)[0];
    MB.CHARS[c.id] = {
      id: c.id, name: c.name, tier: c.type + '형', role: c.concept, color: c.color, img: base.img, builtin: true,
      skill: `[${c.skills[0][0]}] ${c.skills[0][1]}`, skill2: `[${c.skills[1][0]}] ${c.skills[1][1]}`,
    };
  });
})(window.MB = window.MB || {});
"""

# 캐릭터 정의 블록 바로 뒤에 붙임
anchor = """      skill2: '지역 랜드마크를 완성하면 같은 변(라인)에 서 있는 상대들에게 즉시 통행료의 80%를 설계비로 징수합니다.',
    },
  };
})(window.MB = window.MB || {});"""
rep(anchor, anchor + "\n" + CHARS)

# 천사카드 시작 장수: 캐릭터 kit (기본 1장)
rep("""          cards: this.builtin ? Array.from({ length: Math.min(MB.CARD_MAX, BUILTIN.angelCards) }, () => 'angel') : ['angel'], /* 황금카드 보관함 (최대 2장) */""",
    """          cards: this.builtin ? Array.from({ length: Math.min(MB.CARD_MAX, (MB.BI_KITS && MB.BI_KITS[ch] && MB.BI_KITS[ch].angelStart) || BUILTIN.angelCards) }, () => 'angel') : ['angel'], /* 황금카드 보관함 (최대 2장) */""")
rep("""    angelCards: 2,""", """    angelCards: 1, /* 기본 1장 (모루는 2장) */""")
rep("""this.builtin ? `전원 시작 지급: 천사카드 ${BUILTIN.angelCards}장 · 홀짝 선택권 3개`""",
    """this.builtin ? '전원 시작 지급: 천사카드 1장(모루 2장) · 홀짝 선택권 3개'""")

# 월급 보너스
rep("""      let sal = p.ch === 'katrina' ? Math.round(SALARY * 1.5) : SALARY;""",
    """      let sal = p.ch === 'katrina' ? Math.round(SALARY * 1.5) : SALARY;
      if (this.kit(p, 'salaryBonus')) sal = Math.round(sal * (1 + this.kit(p, 'salaryBonus')));""")

# 통행료 받으면 은행 보너스 (pay 끝)
rep("""      if (to) await this.emit('toll', { from: p.idx, to: to.idx, amt: paid, tile: tileIdx });
      if (paid < amt) await this.bankrupt(p, to);""", """      if (to) await this.emit('toll', { from: p.idx, to: to.idx, amt: paid, tile: tileIdx });
      if (to && tileIdx != null && paid > 0 && to.alive && this.kit(to, 'tollBonus') && this.rng() < this.kit(to, 'tollBonus')) {
        const bonus = Math.max(10, Math.round(paid * 0.20));
        to.money += bonus;
        await this.emit('skill', { p: to.idx, icon: '⚡', kind: 'bonus', text: `[번개 보너스] 은행에서 ${bonus}G 더 받아요` });
        await this.emit('gain', { p: to.idx, amt: bonus });
      }
      if (paid < amt) await this.bankrupt(p, to);""")

# 자석: 내장형 뇌온은 가장 가까운 1명만
rep("""      const prob = p.ch === 'psyche' ? 0.82 : (biMag > 0 && !this.hasItem(p, 'magnet') ? biMag : (hasMag ? 0.80 : 0.75));""",
    """      const prob = p.ch === 'psyche' ? 0.82 : (biMag > 0 && !this.hasItem(p, 'magnet') ? biMag : (hasMag ? 0.80 : 0.75));
      if (biMag > 0 && this.kit(p, 'magnetOne') && targets.length > 1) {
        const dist = o => { const d = Math.abs(o.pos - t.i); return Math.min(d, N - d); };
        targets.sort((a, b) => dist(a) - dist(b)); targets.length = 1;
      }""")

# 내 땅 도착: 당근 배달
rep("""      } else if (this.isAlly(p, t)) {
        /* 🚀 로켓엔진 건설장비: 내 도시 도착 시 건설비용의 70% 마블 획득! */""", """      } else if (this.isAlly(p, t)) {
        if (this.kit(p, 'homeCash') && this.rng() < this.kit(p, 'homeCash')) {
          const c = Math.round(this.salaryFor(p) * (this.kit(p, 'homeCashAmt') || 0.20));
          p.money += c;
          await this.emit('skill', { p: p.idx, icon: '🥕', kind: 'bonus', text: `[당근 배달] ${c}G 받았어요` });
          await this.emit('gain', { p: p.idx, amt: c });
        }
        /* 🚀 로켓엔진 건설장비: 내 도시 도착 시 건설비용의 70% 마블 획득! */""")
rep("""        if (t.lm) {
          await this.tryPlaceBlackhole(p, t);""", """        await this.tryLineTakeover(p, t);
        if (this.winner || !p.alive) return;
        if (t.lm) {
          await this.tryPlaceBlackhole(p, t);""")

# 거품 쿠션: 통행료 30% 덜 냄
rep("""        let tollAmt = this.toll(t);
        if (tollAmt > 0 && p.spyExemptLeft > 0) {""", """        let tollAmt = this.toll(t);
        if (tollAmt > 0 && this.kit(p, 'tollCushion') && this.rng() < this.kit(p, 'tollCushion')) {
          const before = tollAmt; tollAmt = Math.round(tollAmt * 0.70);
          await this.emit('skill', { p: p.idx, icon: '🫧', kind: 'bonus', targetTile: t.i, text: `[거품 쿠션] 통행료 ${before}G → ${tollAmt}G` });
        }
        if (tollAmt > 0 && p.spyExemptLeft > 0) {""")

# 블랙홀 빨려 오면 노바 보너스
rep("""            await this.emit('blackholeSuck', { p: p.idx, from: bh.tile, to: bh.whiteTile });""",
    """            await this.emit('blackholeSuck', { p: p.idx, from: bh.tile, to: bh.whiteTile });
            if (this.kit(bhOwner, 'bhBonus')) {
              const c = Math.round(this.salaryFor(bhOwner) * this.kit(bhOwner, 'bhBonus'));
              bhOwner.money += c;
              await this.emit('skill', { p: bhOwner.idx, icon: '🌙', kind: 'bonus', text: `[별빛 충전] ${c}G 받았어요` });
              await this.emit('gain', { p: bhOwner.idx, amt: c });
            }""")

# 알뜰 구매: 빈 땅 사면 땅값 20% 환급 (관광지·도시)
rep("""              await this.tryLineTakeover(p, t);
              await this.checkMonopolyStatus(p);""", """              await this.tryBuyRefund(p, t);
              await this.tryLineTakeover(p, t);
              await this.checkMonopolyStatus(p);""")
rep("""              if (!this.winner && p.alive) await this.tryLineTakeover(p, t);""",
    """              await this.tryBuyRefund(p, t);
              if (!this.winner && p.alive) await this.tryLineTakeover(p, t);""")
rep("""    /* [내장형] 같은 라인 땅을 살 때""", """    async tryBuyRefund(p, t) {
      if (!this.kit(p, 'buyRefund') || this.rng() >= this.kit(p, 'buyRefund')) return;
      const c = Math.round(t.price * (this.kit(p, 'buyRefundAmt') || 0.20));
      p.money += c;
      await this.emit('skill', { p: p.idx, icon: '🪙', kind: 'bonus', targetTile: t.i, text: `[알뜰 구매] 땅값 ${c}G 돌려받았어요` });
      await this.emit('gain', { p: p.idx, amt: c });
    }

    /* [내장형] 같은 라인 땅을 살 때""")

# 자재 할인: 건물(랜드마크 제외) 지으면 건설비 20% 환급
rep("""    async tryAdvBuildPayback(p, t, paidCost) {
      if (paidCost <= 0) return;""", """    async tryAdvBuildPayback(p, t, paidCost) {
      if (paidCost <= 0) return;
      if (!t.lm && this.kit(p, 'buildRefund') && this.rng() < this.kit(p, 'buildRefund')) {
        const c = Math.round(paidCost * (this.kit(p, 'buildRefundAmt') || 0.20));
        p.money += c;
        await this.emit('skill', { p: p.idx, icon: '🧱', kind: 'bonus', targetTile: t.i, text: `[자재 할인] 건설비 ${c}G 돌려받았어요` });
        await this.emit('gain', { p: p.idx, amt: c });
      }""")

open(path, 'w', encoding='utf-8').write(s)
print('ok')

s = open(path, encoding='utf-8').read()
# 내장형: 천사카드 무력화 70%는 그대로 70% (공방 50%로 한 번 더 막는 판정 없음)
rep("""      if (this.hasSub(holder, 'nullify50') && this.rng() < 0.50) {
        await this.emit('shield', { p: holder.idx, by: attacker.idx, text: `🛡️ 공방 50%로 ${attacker.name}의 방어무시(카드 찢기)를 막아냈습니다!` });""",
    """      if (!this.builtin && this.hasSub(holder, 'nullify50') && this.rng() < 0.50) {
        await this.emit('shield', { p: holder.idx, by: attacker.idx, text: `🛡️ 공방 50%로 ${attacker.name}의 방어무시(카드 찢기)를 막아냈습니다!` });""")
open(path, 'w', encoding='utf-8').write(s)
print('ok3')

s = open(path, encoding='utf-8').read()
rep("""      if (p && this.hasItem(p, 'badge')) mult *= 0.75;""", """      if (p && this.hasItem(p, 'badge')) mult *= 0.75;
      if (p && this.kit(p, 'acquireDiscount')) mult *= (1 - this.kit(p, 'acquireDiscount'));""")
open(path, 'w', encoding='utf-8').write(s)
print('ok4')

s = open(path, encoding='utf-8').read()
# 내장형 블랙홀은 설치만 (화이트홀 통행료 x2 증폭 없음)
rep("""      /* 화이트홀 랜드마크 통행료 x2 증폭 */
      landmarkTile.bonusMult = Math.min(80, (landmarkTile.bonusMult || 1) * 2);""", """      /* 화이트홀 랜드마크 통행료 x2 증폭 (내장형 캐릭터 능력은 설치만) */
      if (!biBH || this.hasItem(p, 'blackhole') || hasGauntlet || p.ch === 'mirage') landmarkTile.bonusMult = Math.min(80, (landmarkTile.bonusMult || 1) * 2);
      else if (this.kit(p, 'whiteMult')) landmarkTile.bonusMult = Math.min(80, Math.round((landmarkTile.bonusMult || 1) * this.kit(p, 'whiteMult') * 10) / 10);""")
open(path, 'w', encoding='utf-8').write(s)
print('ok5')

s = open(path, encoding='utf-8').read()
# GPT 검수 반영: 원하는 곳 이동은 자기 턴 전체에 1번 (더블로 다시 굴려도 초기화 안 함)
rep("""        p.lineJumpedThisRoll = false; p.cornerWarpedThisRoll = false; p.ninjaWarpedThisTurn = false; p.warpsThisRoll = 0;
        await this.move(p, d1 + d2);
        if (this.winner) return;""", """        p.lineJumpedThisRoll = false; p.cornerWarpedThisRoll = false; p.ninjaWarpedThisTurn = false;
        await this.move(p, d1 + d2);
        if (this.winner) return;""")
rep("""    async playTurn(p) {
      /* 1. 비눗방울 속박 상태 확인""", """    async playTurn(p) {
      p.warpsThisRoll = 0; /* 내장형: 원하는 곳 이동은 한 턴에 1번 */
      /* 1. 비눗방울 속박 상태 확인""")
# 월급은 세계여행으로 출발점을 넘을 때만 (모서리 이동은 없음)
rep("""      if (pick < from) {
        const sal = this.salaryFor(p);
        p.money += sal; p.laps++; p.lapped = true;
        await this.emit('gain', { p: p.idx, amt: sal });
      }
      await this.emit('warp',""", """      if (pick < from && label === '세계여행') {
        const sal = this.salaryFor(p);
        p.money += sal; p.laps++; p.lapped = true;
        await this.emit('gain', { p: p.idx, amt: sal });
      }
      await this.emit('warp',""")
# 비눗방울: 풀려난 뒤 다음 이동을 마칠 때까지 다시 안 갇힘
rep("""      if (!t.lm || !victim.alive || this.winner || victim.bubbled) return;""",
    """      if (!t.lm || !victim.alive || this.winner || victim.bubbled || (this.builtin && victim.bubbleImmune)) return;""")
rep("""        const bInfo = p.bubbled;
        p.bubbled = null;""", """        const bInfo = p.bubbled;
        p.bubbled = null;
        p.bubbleImmune = true;""")
rep("""      p.pos = cur;
      p.lastPassedTiles = path.map(e => e.i);""", """      p.pos = cur;
      p.bubbleImmune = false;
      p.lastPassedTiles = path.map(e => e.i);""")
open(path, 'w', encoding='utf-8').write(s)
print('ok6')
