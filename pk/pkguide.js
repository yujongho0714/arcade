/* 포켓몬 게임 공용 가이드 — 연습 판(손가락으로 하나씩 짚어 주기) + 실전 코치(매 차례 할 일 말풍선)
   그림: Duelyst 튜토리얼 (CC0) assets/pk/guide/ · 안내 포켓몬: 피카츄 도트
   사용: const GD = PKGuide({ game: 'gem', stage: document.getElementById('stage') });
         await GD.say(target, '글', { wait: 'click' | 'next', btn: '다음' })   — 연습 판 한 단계 (나머지 화면은 막아요)
         GD.coach(target, '글')  — 실전 코치 (막지 않음) · GD.clearCoach() · GD.turn(차례 번호) — 다른 곳을 누르면 그 차례 동안 코치가 풀려요
         target: 선택자 · 요소 · { x, y, w, h } (stage 좌표) · 그걸 돌려주는 함수 · null(가운데 말풍선만) */
(function(){
  const AS = '../assets/pk/guide/';
  let cssDone = false;
  function css(){
    if(cssDone) return; cssDone = true;
    const s = document.createElement('style');
    s.textContent = `
.pkg-layer{position:absolute;inset:0;z-index:85;pointer-events:none}
.pkg-blk{position:absolute;background:rgba(4,8,20,.64);pointer-events:auto}
.pkg-hole{position:absolute;border-radius:12px;box-shadow:0 0 0 3px #ffe28a,0 0 18px 4px rgba(255,226,138,.7);pointer-events:none;animation:pkgPulse 1.1s ease-in-out infinite}
@keyframes pkgPulse{50%{box-shadow:0 0 0 5px #ffe28a,0 0 26px 8px rgba(255,226,138,.85)}}
.pkg-arrow{position:absolute;width:44px;height:41px;background:url(${AS}arrow.webp) center/contain no-repeat;pointer-events:none;animation:pkgBob .8s ease-in-out infinite;filter:drop-shadow(0 3px 4px rgba(0,0,0,.6))}
.pkg-arrow.up{transform:rotate(180deg);animation-name:pkgBobUp}
@keyframes pkgBob{50%{margin-top:-10px}}
@keyframes pkgBobUp{50%{margin-top:10px}}
.pkg-plate{position:absolute;left:10px;width:400px;height:115px;background:url(${AS}plate.webp) 0 0/100% 100% no-repeat;pointer-events:auto;animation:pkgIn .22s ease-out}
@keyframes pkgIn{from{transform:translateY(12px);opacity:0}}
.pkg-plate .pf{position:absolute;left:8px;top:6px;width:100px;height:100px;border-radius:50%;overflow:hidden}
.pkg-plate .pf .pks{bottom:-8px}
.pkg-plate .tx{position:absolute;left:124px;right:34px;top:10px;height:72px;display:flex;align-items:center;font-family:'Do Hyeon',sans-serif;font-size:16px;line-height:1.32;color:#1d2438;word-break:keep-all}
.pkg-plate .nm{position:absolute;left:124px;top:-12px;font-family:'Black Han Sans',sans-serif;font-size:13px;color:#ffe28a;text-shadow:0 1px 0 #000,0 0 4px #000}
.pkg-plate .bt{position:absolute;right:30px;bottom:6px;height:30px;padding:0 16px;border-radius:15px;background:#2b6fd6;color:#fff;font-family:'Black Han Sans',sans-serif;font-size:15px;display:flex;align-items:center;box-shadow:0 3px 0 #163f80}
.pkg-plate .sk{position:absolute;left:124px;bottom:8px;font-family:'Do Hyeon',sans-serif;font-size:12px;color:#8a90a8;text-decoration:underline}
.pkg-plate .hint{position:absolute;right:44px;bottom:10px;font-family:'Do Hyeon',sans-serif;font-size:12px;color:#2b6fd6}
.pkg-tip{position:absolute;width:196px;height:134px;background-size:100% 100%;background-repeat:no-repeat;pointer-events:none;animation:pkgIn .2s ease-out}
.pkg-tip.down{background-image:url(${AS}tip_down.webp)}
.pkg-tip.up{background-image:url(${AS}tip_up.webp)}
.pkg-tip .tx{position:absolute;left:12px;right:12px;display:flex;align-items:center;justify-content:center;text-align:center;font-family:'Do Hyeon',sans-serif;font-size:15px;line-height:1.3;color:#fff;text-shadow:0 1px 2px #000;word-break:keep-all}
.pkg-tip.down .tx{top:8px;height:92px}
.pkg-tip.up .tx{top:34px;height:92px}
.pkg-shake{animation:pkgShake .3s}
@keyframes pkgShake{25%{transform:translateX(-6px)}75%{transform:translateX(6px)}}
.pkg-done{position:absolute;left:50%;top:330px;width:224px;height:156px;margin-left:-112px;background:url(${AS}done.webp) center/contain no-repeat;pointer-events:none;animation:pkgDone 1.6s ease forwards}
@keyframes pkgDone{0%{transform:scale(.4);opacity:0}20%{transform:scale(1.1);opacity:1}80%{opacity:1}100%{opacity:0}}
@media (prefers-reduced-motion:reduce){.pkg-arrow,.pkg-hole{animation:none}}
`;
    document.head.appendChild(s);
  }
  window.PKGuide = function(opt){
    css();
    const stage = opt.stage, key = 'pkg_' + opt.game, layer = document.createElement('div'); layer.className = 'pkg-layer'; stage.appendChild(layer);
    const coachL = document.createElement('div'); coachL.className = 'pkg-layer'; coachL.style.zIndex = 84; stage.appendChild(coachL);
    let on = true; try{ on = localStorage.getItem(key) !== '0'; }catch(e){}
    const scale = () => { const r = stage.getBoundingClientRect(); return r.width / stage.offsetWidth || 1; };
    function rectOf(t){
      if(typeof t === 'function') t = t();
      if(!t) return null;
      if(typeof t === 'string') t = stage.querySelector(t);
      if(!t) return null;
      if(t.x != null && t.w != null) return t;
      const s = stage.getBoundingClientRect(), r = t.getBoundingClientRect(), k = scale();
      if(!r.width && !r.height) return null;
      return { x: (r.left - s.left) / k, y: (r.top - s.top) / k, w: r.width / k, h: r.height / k };
    }
    function face(box){ const d = document.createElement('div'); box.appendChild(d); try{ PKL.sprite(d, opt.face || 'PIKACHU', { sc: 2.4, dir: 'f' }); }catch(e){} }
    let cur = null;
    function clear(){ if(cur){ cancelAnimationFrame(cur.raf); document.removeEventListener('click', cur.onClick, true); cur = null; } layer.innerHTML = ''; }
    /* 연습 판 한 단계 */
    function say(target, text, o = {}){
      clear(); const wait = o.wait || (target ? 'click' : 'next');
      return new Promise(res => {
        const W = stage.offsetWidth, H = stage.offsetHeight, PAD = o.pad != null ? o.pad : 6;
        const blk = [0, 1, 2, 3].map(() => { const b = document.createElement('div'); b.className = 'pkg-blk'; layer.appendChild(b);
          b.addEventListener('click', e => { e.stopPropagation(); e.preventDefault(); if(o.skip === false){ const h = layer.querySelector('.pkg-hole'); if(h){ h.classList.remove('pkg-shake'); h.offsetWidth; h.classList.add('pkg-shake'); } return; } done('skip'); }, true);   // 다른 곳을 누르면 연습이 풀려요 (2026-12-20 종호 님)
          ['pointerdown', 'pointerup', 'touchstart', 'mousedown'].forEach(ev => b.addEventListener(ev, e => e.stopPropagation()));
          return b; });
        const hole = document.createElement('div'); hole.className = 'pkg-hole'; layer.appendChild(hole);
        const arrow = document.createElement('div'); arrow.className = 'pkg-arrow'; layer.appendChild(arrow);
        const plate = document.createElement('div'); plate.className = 'pkg-plate';
        plate.innerHTML = `<div class="pf"></div><div class="nm">${o.who || '피카츄'}</div><div class="tx">${text}</div>${wait === 'next' ? `<div class="bt">${o.btn || '다음'}</div>` : `<div class="hint">${o.hint || '반짝이는 곳을 눌러요'}</div>`}${o.skip !== false ? '<div class="sk">연습 그만하기</div>' : ''}`;
        layer.appendChild(plate); face(plate.querySelector('.pf'));
        ['click', 'pointerdown', 'touchstart', 'mousedown'].forEach(ev => plate.addEventListener(ev, e => e.stopPropagation()));
        const done = v => { clear(); res(v); };
        if(plate.querySelector('.bt')) plate.querySelector('.bt').addEventListener('click', () => { try{ PKL.snd('x_tap'); }catch(e){} done('next'); });
        if(plate.querySelector('.sk')) plate.querySelector('.sk').addEventListener('click', () => done('skip'));
        let lastR = null;
        const place = () => {
          const r = rectOf(target);
          if(!r){ blk[0].style.cssText = `left:0;top:0;width:${W}px;height:${H}px`; [1, 2, 3].forEach(i => blk[i].style.display = 'none'); hole.style.display = arrow.style.display = 'none'; plate.style.top = (H / 2 - 58) + 'px'; }
          else {
            const x = r.x - PAD, y = r.y - PAD, w = r.w + PAD * 2, h = r.h + PAD * 2; lastR = { x, y, w, h };
            [1, 2, 3].forEach(i => blk[i].style.display = ''); hole.style.display = arrow.style.display = '';
            blk[0].style.cssText = `left:0;top:0;width:${W}px;height:${Math.max(0, y)}px`;
            blk[1].style.cssText = `left:0;top:${y + h}px;width:${W}px;height:${Math.max(0, H - y - h)}px`;
            blk[2].style.cssText = `left:0;top:${y}px;width:${Math.max(0, x)}px;height:${h}px`;
            blk[3].style.cssText = `left:${x + w}px;top:${y}px;width:${Math.max(0, W - x - w)}px;height:${h}px`;
            hole.style.cssText = `left:${x}px;top:${y}px;width:${w}px;height:${h}px`;
            const below = y < 120; arrow.className = 'pkg-arrow' + (below ? ' up' : '');
            arrow.style.left = (x + w / 2 - 22) + 'px'; arrow.style.top = (below ? y + h + 6 : y - 48) + 'px';
            const cy = y + h / 2; plate.style.top = (cy > H * .5 ? Math.max(8, Math.min(y - 170, 70)) : Math.min(H - 125, Math.max(y + h + 56, H - 250))) + 'px';
          }
          if(cur) cur.raf = requestAnimationFrame(place);
        };
        cur = { raf: 0, onClick: e => {
          if(wait !== 'click' || !lastR) return; const s = stage.getBoundingClientRect(), k = scale(), X = (e.clientX - s.left) / k, Y = (e.clientY - s.top) / k;
          if(X >= lastR.x && X <= lastR.x + lastR.w && Y >= lastR.y && Y <= lastR.y + lastR.h) setTimeout(() => done('click'), o.after || 60);
        } };
        document.addEventListener('click', cur.onClick, true);
        place();
      });
    }
    /* 실전 코치 */
    let coachKey = '', snoozed = false, turnId = null, coachR = null;
    // 다른 곳을 누르면 이번 차례 동안 코치 말풍선이 풀려요 (2026-12-20 종호 님) · 다음 차례(turn 값이 바뀜)에 다시 나와요
    document.addEventListener('pointerdown', e => {
      if(!coachL.firstChild || !coachR) return;
      const s = stage.getBoundingClientRect(), k = scale(), X = (e.clientX - s.left) / k, Y = (e.clientY - s.top) / k, P = 10;
      if(X >= coachR.x - P && X <= coachR.x + coachR.w + P && Y >= coachR.y - P && Y <= coachR.y + coachR.h + P) return;
      if(e.target && e.target.closest && e.target.closest('#gbtn')) return;
      snoozed = true; clearCoach();
    }, true);
    function turn(id){ if(id !== turnId){ turnId = id; snoozed = false; } }
    function coach(target, text){
      if(!on || snoozed){ clearCoach(); return; }
      const r = rectOf(target); const k2 = text + '|' + (r ? [r.x, r.y].map(Math.round).join(',') : '');
      if(k2 === coachKey) return; coachKey = k2; coachL.innerHTML = ''; if(!text) return;
      const H = stage.offsetHeight, W = stage.offsetWidth;
      coachR = r;
      if(r){
        const ring = document.createElement('div'); ring.className = 'pkg-hole'; ring.style.cssText = `left:${r.x - 4}px;top:${r.y - 4}px;width:${r.w + 8}px;height:${r.h + 8}px`; coachL.appendChild(ring);
        const up = r.y < 220, tip = document.createElement('div'); tip.className = 'pkg-tip ' + (up ? 'up' : 'down');
        tip.style.left = Math.max(4, Math.min(W - 200, r.x + r.w / 2 - 98)) + 'px'; tip.style.top = (up ? r.y + r.h + 2 : r.y - 136) + 'px';
        tip.innerHTML = `<div class="tx">${text}</div>`; coachL.appendChild(tip);
      }
    }
    function clearCoach(){ coachKey = ''; coachR = null; coachL.innerHTML = ''; }
    function cheer(){ const d = document.createElement('div'); d.className = 'pkg-done'; layer.appendChild(d); setTimeout(() => d.remove(), 1700); }
    return {
      say, coach, clearCoach, clear, cheer, rectOf, turn,
      wake(){ snoozed = false; },
      get on(){ return on; },
      set(v){ on = !!v; snoozed = false; try{ localStorage.setItem(key, on ? '1' : '0'); }catch(e){} if(!on) clearCoach(); },
      get practiced(){ try{ return localStorage.getItem(key + '_done') === '1'; }catch(e){ return false; } },
      markPracticed(){ try{ localStorage.setItem(key + '_done', '1'); }catch(e){} }
    };
  };
})();
