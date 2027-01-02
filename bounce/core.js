/* 포켓몬 튕기기: 규칙만 (그림 없음). 화면은 index.html, 숫자는 이 파일 맨 위 B 한 곳 · 2027-01-02
   쏘기 shoot → step 반복 → 다 멈추면 적 차례 foe → 판이 비면 next. 일어난 일은 S.ev 에 쌓이고 화면이 꺼내 그림 */
(function(root){
const B = {
  W: 384, H: 560,                         // 판 크기
  hp: 110, r: 17, atk: 20,                // 우리 체력(둘이 같이 씀), 공 반지름, 기본 공격
  v: 1240, drag: 190, fr: .36, stop: 45,  // 쏘는 빠르기, 느려지기
  dt: 1 / 240, wall: .985, bump: 1.0,
  combo: .05, comboMax: 20,               // 연타 하나마다 공격 +5%, 20번까지
  ultNeed: 34, ultV: 1.18, ultD: 1.5, ultSig: 2.4, ultR: 130,
  buddy: 2.0, buddyR: 62,                 // 짝 기술
  burn: .3, zapN: 4, zap: .65, clone: .5, cloneT: 1.5, boom: .9, boomR: 74, wallUp: .12, wallMax: 5,
  heal: .22, evo: [3, 6], evoAtk: 1.28, lvAtk: 1.07,
  gold: 8
};
/* 고를 수 있는 포켓몬: 진화 3단계, 타고난 능력 */
const MON = {
  f: { k: ['CHARMANDER', 'CHARMELEON', 'CHARIZARD'], nm: ['파이리', '리자드', '리자몽'], t: 'f', c: '#ff7a30', tr: '맞은 적이 불탐', atk: 1.0, v: 1.0, r: 1 },
  w: { k: ['SQUIRTLE', 'WARTORTLE', 'BLASTOISE'], nm: ['꼬부기', '어니부기', '거북왕'], t: 'w', c: '#4aa8ff', tr: '벽에 튕길수록 강해짐', atk: .96, v: 1.0, r: 1.04 },
  g: { k: ['BULBASAUR', 'IVYSAUR', 'VENUSAUR'], nm: ['이상해씨', '이상해풀', '이상해꽃'], t: 'g', c: '#5bd060', tr: '쓰러뜨리면 체력 회복', atk: .98, v: .97, r: 1.08 },
  e: { k: ['PICHU', 'PIKACHU', 'RAICHU'], nm: ['피츄', '피카츄', '라이츄'], t: 'e', c: '#ffd23f', tr: '4번 때릴 때마다 번개', atk: .96, v: 1.1, r: .95 }
};
const CARD = {
  fire:  { nm: '불길', d: '맞은 적이 차례 끝에 불탐', v: l => '피해 ' + 30 * l + '%', max: 3, fx: 'p_flame_pillar', c: '#ff7a30' },
  zap:   { nm: '연쇄 번개', d: '4번 때릴 때마다 번개', v: l => l + 1 + '마리', max: 3, fx: 'p_lightning_strike', c: '#ffd23f' },
  clone: { nm: '분신', d: '첫 타격에 분신 등장', v: l => l + '마리', max: 3, fx: 'p_poof', c: '#cfd8ff' },
  boom:  { nm: '폭발', d: '쓰러진 적이 터짐', v: l => '피해 ' + Math.round(90 * (1 + .3 * (l - 1))) + '%', max: 3, fx: 'p_big_explosion', c: '#ff5a3a' },
  big:   { nm: '거대화', d: '몸이 커지고 세짐', v: l => '+' + 12 * l + '%', max: 3, fx: 'p_ground_slam', c: '#d8a850' },
  wall:  { nm: '벽 차기', d: '벽에 튕길 때마다 공격 증가', v: l => '+' + 12 * l + '%', max: 3, fx: 'p_earth_spike', c: '#c0a060' },
  thru:  { nm: '관통', d: '쓰러뜨리면 그대로 뚫고 감', v: l => '속도 +' + 5 * l + '%', max: 2, fx: 'p_crit_hit', c: '#8ff0ff' },
  heal:  { nm: '회복', d: '판을 깨면 체력 회복', v: l => '+' + Math.round(22 * l) + '%', max: 2, fx: 'healaoe', c: '#5bd060' },
  pal:   { nm: '단짝', d: '짝이 쓰는 기술이 세짐', v: l => '+' + 45 * l + '%', max: 3, fx: 'p_star_fall', c: '#ff8ad0' },
  pow:   { nm: '힘', d: '공격력 증가', v: l => '+' + 18 * l + '%', max: 3, fx: 'p_sunburst', c: '#ffb040' }
};
/* 적: 모양 at = ring 둘레 · line 가로줄 · col 세로줄 · fan 부채꼴 · cross 십자 */
const FOE = {
  RATTATA: { nm: '꼬렛', r: 17, at: 'ring' }, ZUBAT: { nm: '주뱃', r: 17, at: 'fan' }, GEODUDE: { nm: '꼬마돌', r: 18, at: 'ring' }, DIGLETT: { nm: '디그다', r: 15, at: 'col' },
  ODDISH: { nm: '뚜벅쵸', r: 17, at: 'ring' }, VOLTORB: { nm: '찌리리공', r: 17, at: 'line' }, GASTLY: { nm: '고오스', r: 20, at: 'fan' }, SANDSHREW: { nm: '모래두지', r: 18, at: 'line' },
  KOFFING: { nm: '또가스', r: 19, at: 'ring' }, MACHOP: { nm: '알통몬', r: 18, at: 'fan' }, HAUNTER: { nm: '고우스트', r: 21, at: 'cross' }, GRAVELER: { nm: '데구리', r: 21, at: 'line' },
  ONIX: { nm: '롱스톤', r: 38, at: 'line', boss: 1 }, SNORLAX: { nm: '잠만보', r: 40, at: 'ring', boss: 1 }, GENGAR: { nm: '팬텀', r: 36, at: 'cross', boss: 1 }, GYARADOS: { nm: '갸라도스', r: 46, at: 'fan', boss: 1 }, MEWTWO: { nm: '뮤츠', r: 40, at: 'cross', boss: 1 }
};
const BOSSAT = { ONIX: ['line', 'col', 'ring'], SNORLAX: ['ring', 'line', 'ring'], GENGAR: ['cross', 'fan', 'ring'], GYARADOS: ['fan', 'line', 'fan'], MEWTWO: ['cross', 'ring', 'fan'] };
const STAGE = [
  { f: ['RATTATA', 'ZUBAT'], n: 4, hp: 70, d: 15, map: 0 },
  { f: ['ODDISH', 'DIGLETT', 'RATTATA'], n: 5, hp: 94, d: 17, map: 0 },
  { f: ['GEODUDE', 'ZUBAT', 'VOLTORB'], n: 6, hp: 114, d: 20, map: 1 },
  { boss: ['ONIX', 'SNORLAX'], f: ['GEODUDE'], n: 2, hp: 109, bhp: 1030, d: 26, map: 1 },
  { f: ['SANDSHREW', 'KOFFING', 'VOLTORB'], n: 6, hp: 208, d: 24, map: 2 },
  { f: ['MACHOP', 'GASTLY', 'DIGLETT'], n: 7, hp: 247, d: 26, map: 2 },
  { f: ['HAUNTER', 'GRAVELER', 'KOFFING'], n: 7, hp: 330, d: 26, map: 3 },
  { boss: ['GENGAR', 'GYARADOS', 'MEWTWO'], f: ['GASTLY', 'VOLTORB'], n: 3, hp: 280, bhp: 2900, d: 28, map: 3 }
];
const rng = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
/* 난수 상태(rs)를 판 안에 둬서 친구 폰에서도 똑같이 이어짐 */
const seedR = S => { S.R = () => { S.rs = S.rs + 0x6D2B79F5 | 0; let t = Math.imul(S.rs ^ S.rs >>> 15, 1 | S.rs); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; return S; };
const hyp = Math.hypot, clamp = (v, a, b) => v < a ? a : v > b ? b : v;
const has = (S, c) => S.cards[c] || 0;

function make(pair, seed){
  const S = { seed, rs: seed | 0, st: 0, turn: 0, n: 0, hp: B.hp, mhp: B.hp, cards: {}, ult: 0, lv: 0, evo: 0, score: 0, best: 0, kills: 0, en: [], obj: [], ev: [], id: 1, t: 0, ph: 'aim',
    balls: pair.map((m, i) => ({ i, m, x: B.W * (i ? .66 : .34), y: B.H - 62, vx: 0, vy: 0 })) };
  seedR(S); build(S); return S;
}
const radius = (S, b) => B.r * MON[b.m].r * (1 + .12 * has(S, 'big')) * (b.cl ? .75 : 1) * (1 + .05 * S.evo);
const attack = (S, b) => B.atk * MON[b.m].atk * (1 + .12 * has(S, 'big')) * (1 + .18 * has(S, 'pow')) * Math.pow(B.evoAtk, S.evo) * Math.pow(B.lvAtk, S.st) * (b.cl ? B.clone : 1);
const monKey = (S, b) => MON[b.m].k[S.evo];

function build(S){
  const D = STAGE[S.st], R = S.R; S.en = []; S.obj = []; S.n = 0;
  const free = (x, y, r, gap) => [...S.en, ...S.obj].every(o => hyp(o.x - x, o.y - y) > o.r + r + gap) && S.balls.every(b => hyp(b.x - x, b.y - y) > r + 56);
  const put = (k, hp, d, boss) => { const F = FOE[k]; let x, y, t = 0, g = 20; do{ x = 34 + F.r * .5 + R() * (B.W - 68 - F.r); y = (boss ? 120 : 44) + R() * (boss ? 60 : B.H * .66); if(boss) x = B.W / 2; if(++t % 30 === 0) g -= 4; }while(!free(x, y, F.r, g) && t < 220);
    const e = { id: S.id++, k, x, y, r: F.r, hp, mhp: hp, d, boss: boss ? 1 : 0, burn: 0, no: 0, cd: boss ? 2 : 1 + Math.floor(R() * 3) }; S.en.push(e); aimFoe(S, e); return e; };
  if(D.boss) put(D.boss[Math.floor(R() * D.boss.length)], D.bhp, D.d, 1);
  const nb = S.st < 1 ? 1 : 2 + (S.st > 4 ? 1 : 0);
  for(let i = 0; i < nb; i++){ let x, y, t = 0; do{ x = 50 + R() * (B.W - 100); y = 90 + R() * (B.H - 260); }while(!free(x, y, 17, 26) && ++t < 80); if(t < 80) S.obj.push({ x, y, r: 16, k: 'bump' }); }
  for(let i = 0; i < D.n; i++) put(D.f[i % D.f.length], Math.round(D.hp * (.9 + R() * .2)), D.d);
  if(S.st === 0) S.en.forEach((e, i) => { e.cd = i ? 2 + i % 2 : 1; });   // 첫 판은 공격 예고 하나부터 (GPT 검수)
  S.ev.push({ t: 'stage', st: S.st });
}
/* 다음 공격 자리를 미리 정해 둠 (화면의 빨간 바닥 = 실제로 맞는 곳) */
function aimFoe(S, e){
  const list = e.boss ? BOSSAT[e.k] : [FOE[e.k].at], at = list[e.no % list.length], b = S.balls.reduce((a, c) => hyp(c.x - e.x, c.y - e.y) < hyp(a.x - e.x, a.y - e.y) ? c : a);
  e.z = at === 'ring' ? { at, r: e.r + (e.boss ? 86 : 52) } : at === 'fan' ? { at, a: Math.atan2(b.y - e.y, b.x - e.x), w: e.boss ? .55 : .42, r: e.boss ? 330 : 190 } : { at, h: e.boss ? 36 : 23 };
}
function inZone(e, x, y, r){
  const z = e.z, dx = x - e.x, dy = y - e.y, g = r * .35;
  if(z.at === 'ring') return hyp(dx, dy) < z.r + g;
  if(z.at === 'line') return Math.abs(dy) < z.h + g;
  if(z.at === 'col') return Math.abs(dx) < z.h + g;
  if(z.at === 'cross') return Math.abs(dx) < z.h + g || Math.abs(dy) < z.h + g;
  let a = Math.atan2(dy, dx) - z.a; a = Math.atan2(Math.sin(a), Math.cos(a)); return hyp(dx, dy) < z.r + g && Math.abs(a) < z.w + .06;
}
function shoot(S, ang, pw, ult){
  if(S.ph !== 'aim') return false;
  const b = S.balls[S.turn], v = B.v * MON[b.m].v * (.45 + .55 * clamp(pw, 0, 1)) * (ult ? B.ultV : 1);
  if(ult){ if(S.ult < B.ultNeed) return false; S.ult = 0; }
  b.vx = Math.cos(ang) * v; b.vy = Math.sin(ang) * v;
  S.run = { b, mv: [b], combo: 0, wall: 0, ult: ult ? 1 : 0, sig: 0, cl: 0, bud: 0, t: 0, dmg: 0 }; S.ph = 'fly'; S.ev.push({ t: 'shoot', x: b.x, y: b.y, ult: S.run.ult }); return true;
}
function hurt(S, e, d, why, x, y){
  if(e.hp <= 0) return; d = Math.max(1, Math.round(d)); e.hp -= d; const r = S.run; if(r) r.dmg += d; S.score += d;
  S.ev.push({ t: 'hit', e, d, why, x: x == null ? e.x : x, y: y == null ? e.y : y, combo: r ? r.combo : 0, dead: e.hp <= 0 });
  if(e.hp <= 0){ S.kills++; S.score += e.boss ? 1500 : 100; S.ev.push({ t: 'die', e }); if(r && MON[r.b.m].t === 'g' && why !== 'burn') cure(S, 3);
    const l = has(S, 'boom'); if(l){ const q = attack(S, r ? r.b : S.balls[S.turn]) * B.boom * (1 + .3 * (l - 1)); S.ev.push({ t: 'boom', x: e.x, y: e.y, r: B.boomR + 8 * l }); for(const o of S.en) if(o !== e && o.hp > 0 && hyp(o.x - e.x, o.y - e.y) < B.boomR + 8 * l + o.r) hurt(S, o, q, 'boom'); } }
}
function cure(S, n){ const v = Math.min(S.mhp - S.hp, Math.round(n)); if(v > 0){ S.hp += v; S.ev.push({ t: 'cure', n: v }); } }
const near = (S, x, y, no) => S.en.filter(e => e.hp > 0 && e !== no).sort((a, b) => hyp(a.x - x, a.y - y) - hyp(b.x - x, b.y - y));
function touch(S, b, e, nx, ny){
  const r = S.run, sp = hyp(b.vx, b.vy), m = MON[b.m]; r.combo++; if(!b.cl && S.ult < B.ultNeed) S.ult++; S.best = Math.max(S.best, r.combo);
  const wl = has(S, 'wall') * B.wallUp + (m.t === 'w' ? .08 : 0);
  let d = attack(S, b) * (.62 + .38 * Math.min(1.1, sp / B.v)) * (1 + B.combo * Math.min(B.comboMax, r.combo - 1)) * (1 + wl * Math.min(B.wallMax, r.wall)) * (r.ult ? B.ultD : 1);
  const hx = b.x + nx * radius(S, b), hy = b.y + ny * radius(S, b);
  hurt(S, e, d, 'hit', hx, hy);
  const bl = has(S, 'fire') + (m.t === 'f' ? .9 : 0); if(bl && e.hp > 0) e.burn = Math.max(e.burn, attack(S, r.b) * B.burn * bl);
  if(r.ult && !r.sig){ r.sig = 1; S.ev.push({ t: 'sig', e, b: r.b }); for(const o of S.en) if(o.hp > 0 && hyp(o.x - e.x, o.y - e.y) < B.ultR + o.r) hurt(S, o, attack(S, r.b) * B.ultSig, 'sig'); }
  const z = has(S, 'zap') + (m.t === 'e' ? 1 : 0); if(z && r.combo % B.zapN === 0){ const T = near(S, e.x, e.y, e).slice(0, z + 1); if(T.length){ S.ev.push({ t: 'zap', p: [[e.x, e.y], ...T.map(o => [o.x, o.y])] }); T.forEach(o => hurt(S, o, attack(S, r.b) * B.zap, 'zap')); } }
  const c = has(S, 'clone'); if(c && !r.cl && !b.cl){ r.cl = 1; for(let i = 0; i < c; i++){ const a = Math.atan2(-b.vy, -b.vx) + (i - (c - 1) / 2) * .8 + .5, q = { m: b.m, cl: 1, life: B.cloneT, x: b.x, y: b.y, vx: Math.cos(a) * B.v * .8, vy: Math.sin(a) * B.v * .8 }; r.mv.push(q); } S.ev.push({ t: 'clone', x: b.x, y: b.y }); }
}
/* 한 걸음. 움직이는 것이 남아 있으면 true */
function step(S){
  if(S.ph !== 'fly') return false; const r = S.run, dt = B.dt; r.t += dt;
  for(const b of r.mv){ if(b.off) continue; if(b.cl && (b.life -= dt) <= 0){ b.off = 1; S.ev.push({ t: 'poof', x: b.x, y: b.y }); continue; }
    let sp = hyp(b.vx, b.vy); if(sp < B.stop){ b.vx = b.vy = 0; if(b.cl){ b.off = 1; } continue; }
    const q = Math.max(0, sp - (B.drag + B.fr * sp) * dt) / sp; b.vx *= q; b.vy *= q; b.x += b.vx * dt; b.y += b.vy * dt; const R = radius(S, b);
    let w = 0; if(b.x < R){ b.x = R; b.vx = Math.abs(b.vx) * B.wall; w = 1; } else if(b.x > B.W - R){ b.x = B.W - R; b.vx = -Math.abs(b.vx) * B.wall; w = 2; } if(b.y < R){ b.y = R; b.vy = Math.abs(b.vy) * B.wall; w = 3; } else if(b.y > B.H - R){ b.y = B.H - R; b.vy = -Math.abs(b.vy) * B.wall; w = 4; }
    if(w){ if(!b.cl) r.wall++; S.ev.push({ t: 'wall', w, x: b.x, y: b.y, sp }); }
    for(const o of S.obj){ const dx = o.x - b.x, dy = o.y - b.y, L = hyp(dx, dy); if(L < R + o.r && L > 0){ const nx = dx / L, ny = dy / L, vn = b.vx * nx + b.vy * ny; b.x = o.x - nx * (R + o.r); b.y = o.y - ny * (R + o.r); if(vn > 0){ b.vx -= 2 * vn * nx; b.vy -= 2 * vn * ny; const s = hyp(b.vx, b.vy), k = Math.min(B.v * 1.05, s + 190) / s; b.vx *= k; b.vy *= k; S.ev.push({ t: 'bump', o }); } } }
    for(const e of S.en){ if(e.hp <= 0) continue; const dx = e.x - b.x, dy = e.y - b.y, L = hyp(dx, dy) || .01; if(L >= R + e.r){ if(b.in === e.id && L > R + e.r + 2) b.in = 0; continue; } const nx = dx / L, ny = dy / L, vn = b.vx * nx + b.vy * ny;
      if(r.ult && !b.cl){ if(b.in !== e.id){ b.in = e.id; touch(S, b, e, nx, ny); } continue; }
      b.x = e.x - nx * (R + e.r); b.y = e.y - ny * (R + e.r); if(vn <= 0) continue; touch(S, b, e, nx, ny);
      const th = has(S, 'thru'); if(e.hp <= 0 && th){ const s = hyp(b.vx, b.vy), k = Math.min(B.v * 1.05, s * (1 + .05 * th)) / s; b.vx *= k; b.vy *= k; } else { b.vx -= 2 * vn * nx; b.vy -= 2 * vn * ny; } }
    if(!b.cl && !r.bud){ const o = S.balls[1 - b.i]; if(hyp(o.x - b.x, o.y - b.y) < R + radius(S, o)){ const T = near(S, o.x, o.y)[0]; r.bud = 1; if(T){ r.combo++; S.ev.push({ t: 'buddy', from: o, e: T, x: T.x, y: T.y }); const q = attack(S, o) * B.buddy * (1 + .45 * has(S, 'pal')); for(const e of S.en) if(e.hp > 0 && (e === T || hyp(e.x - T.x, e.y - T.y) < B.buddyR + e.r)) hurt(S, e, q * (e === T ? 1 : .6), 'buddy'); } } }
  }
  if(r.mv.some(b => !b.off && (b.vx || b.vy)) && r.t < 14) { if(S.en.every(e => e.hp <= 0)){ for(const b of r.mv){ b.vx *= .985; b.vy *= .985; } } return true; }
  for(const b of r.mv) b.vx = b.vy = 0;
  const o = S.balls[1 - r.b.i], R = radius(S, r.b) + radius(S, o), dx = r.b.x - o.x, dy = r.b.y - o.y, L = hyp(dx, dy) || 1; if(L < R){ r.b.x = clamp(o.x + dx / L * (R + 1), 20, B.W - 20); r.b.y = clamp(o.y + dy / L * (R + 1), 20, B.H - 20); }
  S.ev.push({ t: 'stop', combo: r.combo, dmg: r.dmg }); S.ph = 'foe'; return false;
}
/* 적 차례: 불타기 → 숫자 줄이기 → 0이면 공격. 공격 목록을 돌려줌 */
function foe(S){
  S.n++; S.run = null; const out = [];
  for(const e of S.en) if(e.hp > 0 && e.burn){ const d = e.burn; e.burn = 0; hurt(S, e, d, 'burn'); }
  S.en = S.en.filter(e => e.hp > 0);
  for(const e of S.en){ e.cd--; if(e.cd > 0) continue; const hit = S.balls.filter(b => inZone(e, b.x, b.y, radius(S, b))), d = hit.length ? Math.round(e.d * (hit.length > 1 ? 1.4 : 1)) : 0; out.push({ e, z: { ...e.z }, hit, d }); if(d) S.hp = Math.max(0, S.hp - d); e.no++; e.cd = e.boss ? 2 : 2 + Math.floor(S.R() * 2); e.nz = 1; }
  for(const e of S.en) if(e.nz){ e.nz = 0; aimFoe(S, e); }
  S.ph = S.hp <= 0 ? 'lose' : !S.en.length ? (S.st >= STAGE.length - 1 ? 'win' : 'card') : 'aim'; S.turn = 1 - S.turn; return out;
}
function offer(S){ const P = Object.keys(CARD).filter(k => has(S, k) < CARD[k].max), o = []; while(o.length < 3 && P.length) o.push(P.splice(Math.floor(S.R() * P.length), 1)[0]); return o; }
function pick(S, c){ S.of = null; S.cards[c] = has(S, c) + 1; if(c === 'heal') cure(S, S.mhp * B.heal); next(S); }
function next(S){ S.st++; if(has(S, 'heal')) cure(S, S.mhp * B.heal * S.cards.heal); cure(S, S.mhp * .12); let ev = 0; if(B.evo[S.evo] === S.st){ S.evo++; ev = 1; S.mhp += 20; S.hp += 20; }
  S.balls.forEach((b, i) => { b.x = B.W * (i ? .66 : .34); b.y = B.H - 62; b.vx = b.vy = 0; }); S.ph = 'aim'; build(S); if(ev) S.ev.push({ t: 'evo' }); return ev; }
/* 조준선: 벽·적에 튕기는 길 미리 보기 */
function preview(S, ang, n){
  const b = S.balls[S.turn], R = radius(S, b), P = [[b.x, b.y]]; let x = b.x, y = b.y, dx = Math.cos(ang), dy = Math.sin(ang), left = 620;
  for(let i = 0; i < n && left > 0; i++){ let t = left, nx = 0, ny = 0, hit = null; const tx = dx > 0 ? (B.W - R - x) / dx : dx < 0 ? (R - x) / dx : 1e9, ty = dy > 0 ? (B.H - R - y) / dy : dy < 0 ? (R - y) / dy : 1e9;
    if(tx < t){ t = tx; nx = -Math.sign(dx); ny = 0; } if(ty < t){ t = ty; nx = 0; ny = -Math.sign(dy); }
    for(const o of [...S.en, ...S.obj]){ const ox = x - o.x, oy = y - o.y, rr = R + o.r, bb = ox * dx + oy * dy, c = ox * ox + oy * oy - rr * rr, D = bb * bb - c; if(D <= 0 || bb >= 0) continue; const q = -bb - Math.sqrt(D); if(q > .01 && q < t){ t = q; hit = o; nx = (x + dx * q - o.x) / rr; ny = (y + dy * q - o.y) / rr; } }
    x += dx * t; y += dy * t; left -= t; P.push([x, y]); if(hit){ P.hit = hit; } if(!nx && !ny) break; const d = dx * nx + dy * ny; dx -= 2 * d * nx; dy -= 2 * d * ny; if(hit){ P.push([x + dx * 46, y + dy * 46]); break; } }
  return P;
}
/* 시험용: 규칙만 빨리 돌리기 */
function copy(S){ return seedR(JSON.parse(JSON.stringify({ ...S, R: 0, ev: [], run: null }))); }
/* 친구에게 보낼 만큼만 담기 */
const r1 = v => Math.round(v * 100) / 100;
function pack(S){ return JSON.stringify({ seed: S.seed, rs: S.rs, st: S.st, turn: S.turn, n: S.n, hp: S.hp, mhp: S.mhp, cards: S.cards, ult: S.ult, evo: S.evo, score: S.score, best: S.best, kills: S.kills, id: S.id, ph: S.ph, of: S.of || null, obj: S.obj.map(o => ({ x: r1(o.x), y: r1(o.y), r: o.r, k: o.k })), balls: S.balls.map(b => ({ i: b.i, m: b.m, x: r1(b.x), y: r1(b.y), vx: 0, vy: 0 })), en: S.en.filter(e => e.hp > 0).map(e => ({ id: e.id, k: e.k, x: r1(e.x), y: r1(e.y), r: e.r, hp: e.hp, mhp: e.mhp, d: e.d, boss: e.boss, burn: e.burn, no: e.no, cd: e.cd, z: e.z })) }); }
function unpack(s){ const S = JSON.parse(s); S.cards = S.cards || {}; S.en = S.en || []; S.obj = S.obj || []; S.ev = []; S.t = 0; S.lv = 0; S.run = null; return seedR(S); }
function settle(S){ while(step(S)) if(S.ev.length > 60) S.ev.length = 0; S.ev.length = 0; }
const core = { B, MON, CARD, FOE, STAGE, make, shoot, step, foe, offer, pick, next, preview, inZone, radius, attack, monKey, near, copy, pack, unpack, settle, rng };
if(typeof module !== 'undefined' && module.exports) module.exports = core; else root.BN = core;
})(typeof window !== 'undefined' ? window : globalThis);
