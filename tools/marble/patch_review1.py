"""GPT 검수 2 반영 + 선 정하기 카드 뽑기 - marble/index.html (patch_charwin 뒤)
2026-12-20
 ① 루핀 강제 인수(황금 열쇠) 판정: 한 번 도착(land)에 한 번만
 ③ 내장형 주사위: 많이 빗나가면 판정 글자 MISS
 ②④⑤ 설명을 실제 동작과 맞춤 (튼튼 공사·초고속 건설, 뇌온, 루핀, 노바, 하람 '열차여행')
 ⑤ 하람 '바람 여행'으로 지나가다 날아갈 때 열차여행 칸까지 지나온 친구에게 소매치기·지도 판정
 ⑦ 공통 숫자(공격 방어·카드 찢기·무인도·자석 범위)를 BUILTIN에서 읽기
 ★ 종호 님 12:5x "4인전이든 뭐든 선은 카드 선택으로 정하게": 시작할 때 뒤집힌 카드를 하나씩 골라 숫자 순서대로 차례
"""
import sys
path = sys.argv[1]
s = open(path, encoding='utf-8').read()

def rep(a, b, count=1):
    global s
    n = s.count(a)
    assert n == count, (n, a[:120])
    s = s.replace(a, b)

# ---------- ① 루핀 강제 인수: 한 번 도착에 한 번만 ----------
rep("""    async tryLineTakeover(p, t) {
      const pr = this.kit(p, 'lineTakeover');
      if (!pr || this.winner || !p.alive || this.rng() >= pr) return;""",
    """    async tryLineTakeover(p, t) {
      const pr = this.kit(p, 'lineTakeover');
      if (!pr || this.winner || !p.alive) return;
      /* 한 번 도착(land)에 판정 한 번만 (사면서 짓는 길·내 땅 증축 길이 겹쳐 두 번 굴리던 것 고침) */
      if (p.ltSeq === this.landSeq) return;
      p.ltSeq = this.landSeq;
      if (this.rng() >= pr) return;""")
rep("""    async land(p, t) {
      if (t.owner === -1) {""",
    """    async land(p, t) {
      this.landSeq = (this.landSeq || 0) + 1;
      if (t.owner === -1) {""")

# ---------- ③ 주사위 MISS ----------
rep("""      const rating = ratio <= hitLim ? 'HIT' : (ratio <= CONTROL.goodRatio ? 'GOOD' : 'HIT');""",
    """      const rating = ratio <= hitLim ? 'HIT' : (ratio <= CONTROL.goodRatio ? 'GOOD' : (this.builtin ? 'MISS' : 'HIT'));""")
rep("""            const helmTxt = d.helmetOn ? '👑헬멧 주컨 적중!' : (ok ? '🎯게이지 적중(70%)!' : '🎲30% 랜덤 이동!');""",
    """            const helmTxt = game.builtin ? ({ HIT: '딱 맞췄어요!', GOOD: '조금 빗나갔어요.', MISS: '많이 빗나갔어요.' }[d.rating] || '')
              : (d.helmetOn ? '👑헬멧 주컨 적중!' : (ok ? '🎯게이지 적중(70%)!' : '🎲30% 랜덤 이동!'));""")

# ---------- ②④⑤ 설명 ----------
rep("""['튼튼 공사', '건물 3개를 한 번에 지으면 랜드마크로 변해요', '반반']""",
    """['튼튼 공사', '건물이 3개가 되면 공짜로 랜드마크가 돼요', '반반']""")
rep("""['초고속 건설', '건물 3개를 한 번에 지으면 랜드마크로 변해요', '자주']""",
    """['초고속 건설', '건물이 3개가 되면 공짜로 랜드마크가 돼요', '자주']""")
rep("""['천둥 자석', '랜드마크를 지으면 근처 친구를 끌어와요', '자주']""",
    """['천둥 자석', '랜드마크를 지으면 앞뒤 4칸 친구를 모두 끌어와요', '자주']""")
rep("""['번개 딱지', '친구 땅을 사면 바로 랜드마크가 돼요', '자주']""",
    """['번개 딱지', '친구 땅을 사면 바로 랜드마크가 되고 낸 돈 반을 돌려받아요', '자주']""")
rep("""['황금 왕관', '랜드마크 통행료가 더 비싸져요', '항상']""",
    """['황금 왕관', '랜드마크가 생기면 돈을 조금 돌려받고 통행료도 비싸져요', '항상']""")
rep("""['번개 보너스', '통행료를 받으면 돈을 더 받아요', '자주']""",
    """['번개 보너스', '통행료를 받으면 조금 더 받아요', '자주']""")
rep("""['황금 열쇠', '같은 줄 친구 땅을 억지로 사요', '가끔']""",
    """['황금 열쇠', '같은 줄 친구 땅을 억지로 사요 (친구 땅은 늘 싸게 사요)', '가끔']""")
rep("""['알뜰 구매', '빈 땅을 반값에 사요', '항상']""",
    """['알뜰 구매', '빈 땅을 사면 땅값을 많이 돌려받아요', '항상']""")
rep("""['화이트홀', '블랙홀 랜드마크 통행료가 2배', '항상']""",
    """['화이트홀', '블랙홀을 놓은 랜드마크 통행료가 2배', '항상']""")
rep("""['여행 인수', '날아간 곳의 친구 땅을 반값에 사요', '항상']""",
    """['여행 인수', '날아가서 도착한 친구 땅을 반값에 사요', '항상']""")
rep("""['바람 여행', '세계여행을 지나면 원하는 칸으로 날아가요', '반반']""",
    """['바람 여행', '열차여행 칸에 서거나 지나가면 원하는 칸으로 날아가요', '반반']""")
rep("""          const lbl = p.pos === 24 && this.kit(p, 'travelWarp') >= this.kit(p, 'cornerWarp') ? '세계여행' : '모서리 이동';""",
    """          const lbl = p.pos === 24 && this.kit(p, 'travelWarp') >= this.kit(p, 'cornerWarp') ? '열차여행' : '모서리 이동';""")
rep("""      if (pick < from && label === '세계여행') {""",
    """      if (pick < from && label === '열차여행') {""")

# ---------- ⑤ 지나가다 날아갈 때: 열차여행 칸까지 지나온 친구 판정 ----------
rep("""    async builtinWarp(p, label) {
      if (this.winner || !p.alive || (p.warpsThisRoll || 0) >= BUILTIN.maxWarpsPerRoll) return false;
      const from = p.pos;
      const options = this.tiles.filter(x => x.i !== from && x.kind !== 'jail').map(x => x.i);
      await this.emit('skill', { p: p.idx, icon: '✈️', kind: 'warp', text: `[${label}] 원하는 칸으로 바로 이동할 수 있어요` });
      const pick = await this.ask(p, 'biWarp', { from, options, label });
      if (pick == null || pick < 0 || pick === from || !options.includes(pick)) return false;""",
    """    async builtinWarp(p, label, beforeMove) {
      if (this.winner || !p.alive || (p.warpsThisRoll || 0) >= BUILTIN.maxWarpsPerRoll) return false;
      const from = p.pos;
      const options = this.tiles.filter(x => x.i !== from && x.kind !== 'jail').map(x => x.i);
      await this.emit('skill', { p: p.idx, icon: '✈️', kind: 'warp', text: `[${label}] 원하는 칸으로 바로 이동할 수 있어요` });
      const pick = await this.ask(p, 'biWarp', { from, options, label });
      if (pick == null || pick < 0 || pick === from || !options.includes(pick)) return false;
      if (beforeMove && await beforeMove()) return true; /* 지나온 길 판정 중에 다른 곳으로 끌려가면 그걸로 끝 */
      if (this.winner || !p.alive || p.pos !== from) return true;""")
rep("""      if (!pr || p.pos === 24 || !(p.lastPassedTiles || []).includes(24) || this.rng() >= pr) return false;
      return this.builtinWarp(p, '세계여행');""",
    """      if (!pr || p.pos === 24 || !(p.lastPassedTiles || []).includes(24) || this.rng() >= pr) return false;
      const path = (p.lastPassedTiles || []).slice();
      const k = path.indexOf(24);
      return this.builtinWarp(p, '열차여행', async () => {
        /* 날아가기로 했으면 열차여행 칸(24)까지 지나온 친구에게만 소매치기·지도 판정 (그 뒤 길은 안 감) */
        const realPos = p.pos;
        p.pos = 24; p.lastPassedTiles = path.slice(0, k);
        await this.checkMirageSteal(p);
        if (this.winner || !p.alive) return true;
        if (p.pos !== 24) return true; /* 지도에 걸려 다른 랜드마크로 끌려감 */
        p.pos = realPos; p.lastPassedTiles = [];
        return false;
      });""")

# ---------- ⑦ 공통 숫자는 BUILTIN에서 ----------
rep("""      if (this.hasSub(defender, 'nullify50') && this.rng() < 0.50) {""",
    """      if (this.hasSub(defender, 'nullify50') && this.rng() < (this.builtin ? BUILTIN.nullify : 0.50)) {""")
rep("""      if (!attacker || this.sameSide(holder, attacker) || !this.canTear(attacker) || this.rng() >= 0.70) return false;""",
    """      if (!attacker || this.sameSide(holder, attacker) || !this.canTear(attacker) || this.rng() >= (this.builtin ? BUILTIN.tear : 0.70)) return false;""")
rep("""          if (p.ch === 'watson' || (this.hasSub(p, 'island80') && this.rng() < 0.80)) {""",
    """          if (p.ch === 'watson' || (this.hasSub(p, 'island80') && this.rng() < (this.builtin ? BUILTIN.island : 0.80))) {""")
rep("""        if (hasMag && d <= 4) {""",
    """        if (hasMag && d <= (this.builtin ? BUILTIN.magnetRange : 4)) {""")

# ---------- 루핀 보완 (중복 판정 고친 뒤 1:1 44%·3인 26%로 약해짐 → 시뮬 V3안) ----------
rep("""kit: { lineTakeover: 0.30, acquireDiscount: 0.30, buyRefund: 1, buyRefundAmt: 0.50, noSell: 0.80 }""",
    """kit: { lineTakeover: 0.40, acquireDiscount: 0.30, buyRefund: 1, buyRefundAmt: 0.70, noSell: 0.90 }""")

# ---------- ★ 선 정하기: 카드 뽑기 ----------
rep("""      this.cur = 0;
      this.round = 0;
      this.maxRounds = opt.maxRounds || MAX_ROUNDS;""",
    """      this.cur = 0;
      this.order = this.players.map(q => q.idx); /* 차례 순서 (카드 뽑기로 정함) */
      this.oi = 0;
      this.orderCards = null;
      this.round = 0;
      this.maxRounds = opt.maxRounds || MAX_ROUNDS;""")
rep("""    async run() {
      await this.emit('start', {});""",
    """    /* 선 정하기: 뒤집힌 숫자 카드를 한 장씩 골라 숫자가 작은 사람부터 (2:2는 팀이 번갈아) */
    async pickOrder() {
      const n = this.players.length;
      const nums = Array.from({ length: n }, (_, k) => k + 1);
      for (let k = n - 1; k > 0; k--) { const j = Math.floor(this.rng() * (k + 1)); [nums[k], nums[j]] = [nums[j], nums[k]]; }
      const takenBy = Array(n).fill(-1);
      await this.emit('orderPickStart', { n });
      for (const p of this.players) {
        const free = takenBy.map((v, k) => v < 0 ? k : -1).filter(k => k >= 0);
        let slot = p.ai ? null : await this.io.ask('orderPick', { n, free: free.slice(), takenBy: takenBy.slice() }, p);
        if (!free.includes(slot)) slot = free[Math.floor(this.rng() * free.length)];
        takenBy[slot] = p.idx;
        await this.emit('orderPicked', { p: p.idx, slot, num: nums[slot] });
      }
      const numOf = {};
      takenBy.forEach((pi, slot) => { numOf[pi] = nums[slot]; });
      let order = this.players.map(q => q.idx).sort((a, b) => numOf[a] - numOf[b]);
      if (this.mode === '2v2') {
        const t0 = order.filter(i => this.players[i].team === this.players[order[0]].team);
        const t1 = order.filter(i => this.players[i].team !== this.players[order[0]].team);
        order = []; for (let k = 0; k < Math.max(t0.length, t1.length); k++) { if (t0[k] != null) order.push(t0[k]); if (t1[k] != null) order.push(t1[k]); }
      }
      this.order = order; this.oi = 0; this.cur = order[0];
      this.orderCards = { nums, takenBy, numOf };
      await this.emit('orderResult', { order: order.slice(), numOf, nums: nums.slice(), takenBy: takenBy.slice() });
    }

    async run() {
      await this.emit('start', {});
      if (!this.opt || !this.opt.fixedOrder) await this.pickOrder();""")
rep("""        this.cur = (this.cur + 1) % this.players.length;
        if (this.cur === 0) {
          this.round++;""",
    """        this.oi = (this.oi + 1) % this.order.length;
        this.cur = this.order[this.oi];
        if (this.oi === 0) {
          this.round++;""")

rep("""    constructor(opt) {
      this.io = opt.io;""", """    constructor(opt) {
      this.opt = opt;
      this.io = opt.io;""")
# 미리보기·연습용 게임은 순서 고정(나 먼저)
rep("""new MB.Game({ chars: [myId, oppId], mode: '1v1', mapMode: 'god', items: isChar ? [] : [id], subOpts: [], aiLevel: 4,""",
    """new MB.Game({ fixedOrder: true, chars: [myId, oppId], mode: '1v1', mapMode: 'god', items: isChar ? [] : [id], subOpts: [], aiLevel: 4,""")
rep("""new MB.Game({ chars: [myId, oppId], mode: '1v1', mapMode: isWater ? 'water' : 'god', items: [], subOpts: [], aiLevel: 4,""",
    """new MB.Game({ fixedOrder: true, chars: [myId, oppId], mode: '1v1', mapMode: isWater ? 'water' : 'god', items: [], subOpts: [], aiLevel: 4,""")

# ---------- ★ 선 정하기 화면 (공용 assets/turnpick) ----------
rep("""</head>""", """<script src="../assets/turnpick/turnpick.js"></script>
</head>""")
rep("""          case 'biWarp': return ui.pickTile(""", """          case 'orderPick': return MB.tpUI ? MB.tpUI.waitPick(d.free) : null;
          case 'biWarp': return ui.pickTile(""")
rep("""          case 'turnStart':
            view.reach = null;""", """          case 'orderPickStart': {
            if (!window.TurnPick) break;
            const tpSnd = { shuffle: 'roll', pick: 'click', flip: 'pop', go: 'skill' };
            MB.tpUI = TurnPick.create({ n: d.n, fast: Boolean(auto || MB.practice.auto), sound: k => MB.sfx(tpSnd[k]) });
            break;
          }
          case 'orderPicked': {
            const pl = game.players[d.p];
            if (MB.tpUI) await MB.tpUI.reveal(d.slot, d.num, { name: d.p === 0 ? '나' : pl.name, color: (MB.CHARS[pl.ch] || {}).color, me: d.p === 0, ai: pl.ai });
            break;
          }
          case 'orderResult': {
            if (MB.tpUI) {
              await MB.tpUI.result(d.order.map(i => ({ name: game.players[i].name, num: d.numOf[i], me: i === 0 })));
              MB.tpUI.close(); MB.tpUI = null;
            }
            break;
          }
          case 'turnStart':
            view.reach = null;""")

open(path, 'w', encoding='utf-8').write(s)
print('ok')
