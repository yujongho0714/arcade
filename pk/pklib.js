/* 포켓몬 공용: 카드 그림 · 주얼 · 도트 포켓몬 · 효과 · 소리 (끝말 오락실 새 게임들이 같이 씀) */
(function(){
const ATK = '../../attack/', AS = '../assets/pk/';
const POOL = [["파이리", "f", 1, "CHARMANDER", 0], ["식스테일", "f", 1, "VULPIX", 1], ["가디", "f", 1, "GROWLITHE", 2], ["포니타", "f", 1, "PONYTA", 3], ["브케인", "f", 1, "CYNDAQUIL", 4], ["아차모", "f", 1, "TORCHIC", 5], ["불꽃숭이", "f", 1, "CHIMCHAR", 6], ["마그비", "f", 1, "MAGBY", 7], ["리자드", "f", 2, "CHARMELEON", 8], ["나인테일", "f", 2, "NINETALES", 9], ["윈디", "f", 2, "ARCANINE", 10], ["날쌩마", "f", 2, "RAPIDASH", 11], ["마그케인", "f", 2, "QUILAVA", 12], ["영치코", "f", 2, "COMBUSKEN", 13], ["리자몽", "f", 3, "CHARIZARD", 14], ["블레이범", "f", 3, "TYPHLOSION", 15], ["번치코", "f", 3, "BLAZIKEN", 16], ["마그마번", "f", 3, "MAGMORTAR", 17], ["꼬부기", "w", 1, "SQUIRTLE", 18], ["고라파덕", "w", 1, "PSYDUCK", 19], ["발챙이", "w", 1, "POLIWAG", 20], ["셀러", "w", 1, "SHELLDER", 21], ["잉어킹", "w", 1, "MAGIKARP", 22], ["리아코", "w", 1, "TOTODILE", 23], ["물짱이", "w", 1, "MUDKIP", 24], ["팽도리", "w", 1, "PIPLUP", 25], ["어니부기", "w", 2, "WARTORTLE", 26], ["골덕", "w", 2, "GOLDUCK", 27], ["슈륙챙이", "w", 2, "POLIWHIRL", 28], ["파르셀", "w", 2, "CLOYSTER", 29], ["엘리게이", "w", 2, "CROCONAW", 30], ["늪짱이", "w", 2, "MARSHTOMP", 31], ["거북왕", "w", 3, "BLASTOISE", 32], ["강챙이", "w", 3, "POLIWRATH", 33], ["장크로다일", "w", 3, "FERALIGATR", 34], ["대짱이", "w", 3, "SWAMPERT", 35], ["이상해씨", "g", 1, "BULBASAUR", 36], ["뚜벅쵸", "g", 1, "ODDISH", 37], ["모다피", "g", 1, "BELLSPROUT", 38], ["치코리타", "g", 1, "CHIKORITA", 39], ["나무지기", "g", 1, "TREECKO", 40], ["모부기", "g", 1, "TURTWIG", 41], ["해너츠", "g", 1, "SUNKERN", 42], ["체리버", "g", 1, "CHERUBI", 43], ["이상해풀", "g", 2, "IVYSAUR", 44], ["냄새꼬", "g", 2, "GLOOM", 45], ["우츠동", "g", 2, "WEEPINBELL", 46], ["베이리프", "g", 2, "BAYLEEF", 47], ["나무돌이", "g", 2, "GROVYLE", 48], ["수풀부기", "g", 2, "GROTLE", 49], ["이상해꽃", "g", 3, "VENUSAUR", 50], ["라플레시아", "g", 3, "VILEPLUME", 51], ["우츠보트", "g", 3, "VICTREEBEL", 52], ["메가니움", "g", 3, "MEGANIUM", 53], ["피카츄", "e", 1, "PIKACHU", 54], ["코일", "e", 1, "MAGNEMITE", 55], ["찌리리공", "e", 1, "VOLTORB", 56], ["에레브", "e", 1, "ELECTABUZZ", 57], ["메리프", "e", 1, "MAREEP", 58], ["꼬링크", "e", 1, "SHINX", 59], ["파치리스", "e", 1, "PACHIRISU", 60], ["피츄", "e", 1, "PICHU", 61], ["라이츄", "e", 2, "RAICHU", 62], ["레어코일", "e", 2, "MAGNETON", 63], ["붐볼", "e", 2, "ELECTRODE", 64], ["에레키블", "e", 2, "ELECTIVIRE", 65], ["보송송", "e", 2, "FLAAFFY", 66], ["럭시오", "e", 2, "LUXIO", 67], ["자포코일", "e", 3, "MAGNEZONE", 68], ["전룡", "e", 3, "AMPHAROS", 69], ["렌트라", "e", 3, "LUXRAY", 70], ["일레도리자드", "e", 3, "HELIOLISK", 71], ["캐이시", "p", 1, "ABRA", 72], ["고오스", "p", 1, "GASTLY", 73], ["랄토스", "p", 1, "RALTS", 74], ["야돈", "p", 1, "SLOWPOKE", 75], ["내루미", "p", 1, "LICKITUNG", 76], ["메탕", "p", 1, "BELDUM", 77], ["요가랑", "p", 1, "MEDITITE", 78], ["삐삐", "p", 1, "CLEFAIRY", 79], ["윤겔라", "p", 2, "KADABRA", 80], ["고우스트", "p", 2, "HAUNTER", 81], ["킬리아", "p", 2, "KIRLIA", 82], ["야도란", "p", 2, "SLOWBRO", 83], ["메탕구", "p", 2, "METANG", 84], ["요가램", "p", 2, "MEDICHAM", 85], ["후딘", "p", 3, "ALAKAZAM", 86], ["팬텀", "p", 3, "GENGAR", 87], ["가디안", "p", 3, "GARDEVOIR", 88], ["메타그로스", "p", 3, "METAGROSS", 89], ["뮤츠", "L", 4, "MEWTWO", 90], ["루기아", "L", 4, "LUGIA", 91], ["썬더", "L", 4, "ZAPDOS", 92], ["파이어", "L", 4, "MOLTRES", 93], ["프리져", "L", 4, "ARTICUNO", 94], ["뮤", "L", 4, "MEW", 95], ["레쿠쟈", "L", 4, "RAYQUAZA", 96], ["칠색조", "L", 4, "HOOH", 97], ["라티아스", "L", 4, "LATIAS", 98], ["세레비", "L", 4, "CELEBI", 99]].map(a => ({ nm: a[0], t: a[1], tier: a[2], k: a[3], ai: a[4] }));
const T = {
  f: { nm: '불꽃', c: '#e8542a', d: '#9a2e10', gem: AS + 'jw_f.webp', ic: AS + 'jwi_f.webp' },
  w: { nm: '물', c: '#2f7ee8', d: '#1a4c96', gem: AS + 'jw_w.webp', ic: AS + 'jwi_w.webp' },
  g: { nm: '풀', c: '#3fae4a', d: '#25702c', gem: AS + 'jw_g.webp', ic: AS + 'jwi_g.webp' },
  e: { nm: '전기', c: '#e8b400', d: '#8a6a00', gem: AS + 'jw_e.webp', ic: AS + 'jwi_e.webp' },
  p: { nm: '에스퍼', c: '#9b4ddb', d: '#5a2490', gem: AS + 'jw_p.webp', ic: AS + 'jwi_p.webp' },
  m: { nm: '마스터볼', c: '#7a6a90', d: '#3e3450', gem: AS + 'jw_m.webp', ic: AS + 'jwi_m.webp' }
};
const TYPES = ['f', 'w', 'g', 'e', 'p'];
/* 카드 그림 (cards.webp: 10칸 x 10줄) */
function cardBg(ai){ if(ai < 0) return 'background:#2a2238'; const c = ai % 10, r = Math.floor(ai / 10); return `background-image:url(${AS}cards.webp);background-size:1000% 1000%;background-position:${c / 9 * 100}% ${r / 9 * 100}%`; }
/* 도트 포켓몬 (포켓 나이츠 시트: 가로 칸 · 세로 8방향, 0=앞 4=뒤) */
let DEX = null, dexP = null;
function loadDex(){ return dexP || (dexP = fetch(ATK + 'world/dex.json').then(r => r.json()).then(d => { DEX = d; }).catch(() => { DEX = {}; })); }
function entry(k){ const v = DEX && DEX[k]; if(!v) return null; const an = v.find(x => x && typeof x === 'object' && !Array.isArray(x)) || {}; const ext = typeof v[7] === 'string' ? v[7] : 'png'; return { k, n: v[0], nm: v[1], types: v[2], st: v[3], an, ext }; }
const IMC = {};
function sheet(e, an){ const a = e.an[an] || e.an.idle; if(!a) return null; const key = e.k + '/' + a[0]; if(!IMC[key]){ const im = new Image(); im.src = ATK + 'poke/rz/' + e.k + '/' + a[0] + '-Anim.' + e.ext; IMC[key] = im; } return { im: IMC[key], w: a[1], h: a[2], n: a[3], d: a[4], tot: a[4].reduce((x, y) => x + y, 0) }; }
const ROW = { f: 0, fr: 1, r: 2, br: 3, b: 4, bl: 5, l: 6, fl: 7 };
const SPRS = new Set(); let raf = 0;
function sprite(el, k, opt = {}){
  const s = { el, k, dir: opt.dir || 'f', H: opt.h || 60, SC: opt.sc || 0, FOOT: opt.foot || 0, t0: performance.now() - Math.random() * 2000, once: null, e: null };
  el._pks = s; el.classList.add('pks'); SPRS.add(s);
  loadDex().then(() => { s.e = entry(k); if(s.e){ sheet(s.e, 'idle'); sheet(s.e, 'attack'); sheet(s.e, 'hurt'); } });
  if(!raf) raf = requestAnimationFrame(loop); return s;
}
function setDir(el, d){ if(el && el._pks) el._pks.dir = d; }
function play(el, an, cb){ const s = el && el._pks; if(!s || !s.e || !s.e.an[an]){ if(cb) cb(); return 0; } const sh = sheet(s.e, an); s.once = an; s.onceT = performance.now(); s.cb = cb; return sh ? sh.tot / 60 * 1000 : 0; }
function loop(now){
  raf = 0;
  for(const s of SPRS){
    if(!s.el.isConnected){ if(now - s.t0 > 4000) SPRS.delete(s); continue; }
    const e = s.e; if(!e) continue;
    let an = s.once || 'idle', sh = sheet(e, an); if(!sh || !sh.im.naturalWidth){ if(s.once){ an = 'idle'; sh = sheet(e, 'idle'); } if(!sh || !sh.im.naturalWidth) continue; }
    const base = sheet(e, 'idle'); const sc = s.SC || s.H / ((base && base.h) || sh.h);
    const t = (now - (s.once ? s.onceT : s.t0)) / 1000 * 60;
    if(s.once && t >= sh.tot){ s.once = null; const cb = s.cb; s.cb = null; if(cb) setTimeout(cb, 0); continue; }
    let r = t % sh.tot, f = 0; for(let i = 0; i < sh.n; i++){ r -= sh.d[i]; if(r < 0){ f = i; break; } }
    const rows = Math.max(1, Math.round(sh.im.naturalHeight / sh.h)), row = rows >= 8 ? (ROW[s.dir] || 0) : 0;
    const st = s.el.style, W = sh.w * sc, H = sh.h * sc;
    st.width = W + 'px'; st.height = H + 'px'; st.marginLeft = (-W / 2) + 'px'; if(s.FOOT) st.marginBottom = (-((base && base.h) || sh.h) * sc * s.FOOT) + 'px';
    st.backgroundImage = `url(${sh.im.src})`; st.backgroundSize = `${sh.im.naturalWidth * sc}px ${sh.im.naturalHeight * sc}px`;
    st.backgroundPosition = `${-f * W}px ${-row * H}px`;
  }
  if(SPRS.size) raf = requestAnimationFrame(loop);
}
/* 효과 (world/fx 도트 효과) [칸 너비, 높이, 칸 수, 기준 x, y, 길이초] */
const FXA = { boom: [256, 252, 12], implode: [256, 244, 16],
  p_mana_burst: [172, 145, 12, 90, 120, 1.13], p_star_fall: [172, 153, 12, 95, 132, 1.13], p_big_explosion: [280, 196, 12, 141, 164, 1.13], p_plasma_explosion: [205, 190, 12, 108, 95, 1.13], p_small_explosion: [198, 172, 12, 99, 129, 1.13], p_fire_ring: [212, 122, 12, 106, 87, 1.13], p_holy_pillar: [192, 228, 12, 96, 204, 1.13], p_sunburst: [110, 110, 12, 55, 55, 1.13], p_crit_hit: [174, 131, 12, 77, 102, .83], p_lightning_strike: [231, 262, 12, 115, 227, 1.13], p_thunderclap: [250, 151, 12, 125, 120, 1.13], p_dark_explosion: [246, 218, 12, 123, 177, 1.13], p_poof: [88, 74, 12, 43, 63, 1.13], p_loot_beam: [65, 168, 12, 32, 158, 1.23], p_frost_nova: [248, 136, 12, 124, 96, 1.13] };
Object.keys(FXA).forEach(k => setTimeout(() => { const i = new Image(); i.src = ATK + 'world/fx/' + k + '.webp'; }, 300));
function fx(box, name, x, y, size, flip){
  const A = FXA[name]; if(!A || !box) return; const [fw, fh, n] = A, dur = (A[5] || n / 18) * 1000, sc = size / Math.max(fw, fh);
  const ax = A[3] != null ? A[3] : fw / 2, ay = A[4] != null ? A[4] : fh / 2;
  const d = document.createElement('div');
  d.style.cssText = `position:absolute;pointer-events:none;z-index:60;image-rendering:pixelated;left:${x - ax * sc}px;top:${y - ay * sc}px;width:${fw * sc}px;height:${fh * sc}px;background-image:url(${ATK}world/fx/${name}.webp);background-size:${fw * n * sc}px ${fh * sc}px;${flip ? 'transform:scaleX(-1);' : ''}`;
  box.appendChild(d); let f = 0; const step = () => { if(f >= n){ d.remove(); return; } d.style.backgroundPosition = `${-f * fw * sc}px 0`; f++; setTimeout(step, dur / n); }; step();
}
const TYPE_FX = { f: 'p_big_explosion', w: 'p_frost_nova', g: 'p_star_fall', e: 'p_lightning_strike', p: 'p_dark_explosion', m: 'p_holy_pillar' };
/* 소리 */
let AC = null, muted = false; const BUF = {};
function ac(){ if(!AC){ try{ AC = new (window.AudioContext || window.webkitAudioContext)(); }catch(e){} } if(AC && AC.state === 'suspended') AC.resume(); return AC; }
async function load(n){ if(BUF[n] !== undefined) return BUF[n]; BUF[n] = null; try{ const r = await fetch('../assets/sfx/' + n + '.mp3'); BUF[n] = await ac().decodeAudioData(await r.arrayBuffer()); }catch(e){ BUF[n] = null; } return BUF[n]; }
function snd(n, rate = 1, vol = .7){ if(muted) return; const a = ac(); if(!a) return; const go = b => { if(!b) return; const s = a.createBufferSource(), g = a.createGain(); s.buffer = b; s.playbackRate.value = rate; g.gain.value = vol; s.connect(g).connect(a.destination); s.start(); }; if(BUF[n]) go(BUF[n]); else load(n).then(go); }
function preload(list){ list.forEach(n => setTimeout(() => { try{ load(n); }catch(e){} }, 80)); }
function setMute(v, key){ muted = v; try{ localStorage.setItem(key || 'pk_mute', v ? '1' : '0'); }catch(e){} }
try{ muted = localStorage.getItem('pk_mute') === '1'; }catch(e){}
/* 화면 맞추기 */
function fit(stage, W, H){ const go = () => { const s = Math.min(innerWidth / W, innerHeight / H); stage.style.transform = `translate(-50%,-50%) scale(${s})`; PKL.scale = s; }; addEventListener('resize', go); go(); }
const pick = a => a[Math.floor(Math.random() * a.length)];
const shuffle = a => { for(let i = a.length - 1; i > 0; i--){ const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
window.PKL = { ATK, AS, POOL, T, TYPES, cardBg, loadDex, entry, sprite, setDir, play, fx, TYPE_FX, snd, preload, setMute, get muted(){ return muted; }, fit, pick, shuffle, scale: 1 };
})();
