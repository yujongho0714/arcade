/* 포켓몬 기술 연출 (듀엘 · 오토배틀이 같이 씀) — 2026-12-20 종호 님 "포켓몬들이 각자 맞게끔 스킬 쓰고 이펙트도 나가야함"
   기술 이름: pk/pkmoves.js (포켓몬마다 필살기·기본기)
   기술 연출: attack 저장소 poke/pkfx.js (포켓몬 어드벤처와 같은 연출) · 없으면 pklib 도트 효과로 대신해요
   사용: PKSkill.init(stage)
         await PKSkill.cast('PIKACHU', {x, y}, {x, y}, { sig: true, onhit(){ ...피해 표시... }, k: 1 })
         sig: true = 필살기(이름 표시 + 큰 연출) · false = 기본기 · PKSkill.off = true 면 연출 없이 onhit만 (시뮬레이션용) */
(function(){
  const ATK = '../../attack/';
  const TCOL = { NORMAL: '#c8c0a0', FIRE: '#ff7a30', WATER: '#4aa8ff', ELECTRIC: '#ffd23f', GRASS: '#5bd060', ICE: '#8ff0ff', FIGHTING: '#e05030', POISON: '#b050e0', GROUND: '#d8a850', FLYING: '#a8c0ff', PSYCHIC: '#ff60b0', BUG: '#a8c020', ROCK: '#c0a060', GHOST: '#8060c0', DRAGON: '#8050ff', DARK: '#705848', STEEL: '#b8c8d8', FAIRY: '#ffa0d8' };
  const OLD = { FIRE: 'f', WATER: 'w', GRASS: 'g', ELECTRIC: 'e', PSYCHIC: 'p' };
  let stage = null, ready = false, cssDone = false;
  function css(){
    if(cssDone) return; cssDone = true; const s = document.createElement('style');
    s.textContent = `.pksk-nm{position:absolute;z-index:72;pointer-events:none;transform:translate(-50%,-100%);white-space:nowrap;padding:3px 12px 4px;border-radius:8px;font-family:'Do Hyeon',sans-serif;font-size:19px;line-height:1.1;color:#fff;background:rgba(10,12,24,.82);border:2px solid var(--c);box-shadow:0 0 10px var(--c);text-shadow:0 1px 2px #000;animation:pkskNm 1.2s ease-out forwards}
.pksk-nm.s{font-size:15px;padding:2px 8px 3px;border-width:1px}
@keyframes pkskNm{0%{opacity:0;margin-top:8px;transform:translate(-50%,-100%) scale(.7)}12%{opacity:1;margin-top:0;transform:translate(-50%,-100%) scale(1.08)}22%{transform:translate(-50%,-100%) scale(1)}80%{opacity:1}100%{opacity:0;margin-top:-10px}}`;
    document.head.appendChild(s);
  }
  function init(el){
    stage = el; css();
    if(window.PKFX && !ready){ try{ PKFX.VFX.setBase(ATK + 'poke/vfx/'); PKFX.host(el); ready = true; }catch(e){ ready = false; } }
  }
  function info(k, sig){
    const m = window.PKMOVES && PKMOVES[k]; if(!m) return null;
    return sig ? { id: m[1], nm: m[2], t: m[5] || m[0], pw: Math.max(60, m[7] || 80) } : { id: m[3], nm: m[4], t: m[6] || m[0], pw: Math.max(40, m[8] || 40) };
  }
  function nameTag(x, y, mv, small){
    if(!stage) return; const d = document.createElement('div'); d.className = 'pksk-nm' + (small ? ' s' : '');
    d.style.setProperty('--c', TCOL[mv.t] || '#fff'); d.style.left = x + 'px'; d.style.top = y + 'px'; d.textContent = mv.nm;
    stage.appendChild(d); setTimeout(() => d.remove(), 1250);
  }
  function cast(k, a, b, o = {}){
    const mv = info(k, !!o.sig);
    const hit = (() => { let done = false; return () => { if(done) return; done = true; try{ o.onhit && o.onhit(mv); }catch(e){} }; })();
    if(window.PKSkill.off || !stage){ hit(); return Promise.resolve(mv); }
    if(mv && o.tag !== false) nameTag(a.x, a.y - (o.tagUp || 60), mv, !o.sig);
    if(mv && ready && (!o.light || (PKFX.busy || 0) < 3)){
      const k2 = o.k || 1;
      const p = PKFX.run(mv.id, a.x, a.y, b.x, b.y, { type: mv.t, name: mv.nm, power: mv.pw, size: (o.sig ? 78 : 52) * k2, onhit: hit });
      // 연출이 멈추는 일이 있어도 게임은 계속 (최대 2.4초)
      return Promise.race([p, new Promise(r => setTimeout(r, 2400))]).then(() => { hit(); return mv; });
    }
    // 연출 파일이 없으면 예전 도트 효과
    try{ const t = OLD[mv && mv.t] || 'f'; PKL.fx(stage, PKL.TYPE_FX[t] || 'p_crit_hit', b.x, b.y - 20, (o.sig ? 120 : 70) * (o.k || 1)); }catch(e){}
    return new Promise(r => setTimeout(() => { hit(); r(mv); }, 220));
  }
  window.PKSkill = { init, cast, info, off: false, get ready(){ return ready; } };
})();
