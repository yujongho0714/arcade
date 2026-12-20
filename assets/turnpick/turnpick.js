/* 선 정하기 카드 뽑기 — 끝말 오락실 차례가 있는 게임 공용 (2026-12-20)
   종호 님: "4인전이든 뭐든 선은 카드 선택으로 정하게 다른게임도 마찬가지 턴있는 건"
   뒤집힌 숫자 카드를 한 장씩 골라, 숫자가 작은 사람부터 차례.
   카드 그림: back.webp / front.webp (제미나이 나노바나나, design/cards_sheet_v1.jpg)

   쓰는 법 1) 한 번에: TurnPick.run({ players:[{name, color, ai, me}], rng, sound }) → Promise<{ order:[자리번호...], num:{자리번호:숫자} }>
   쓰는 법 2) 나눠서(게임 엔진이 순서를 정할 때): const ui = TurnPick.create({ n, sound });
              await ui.waitPick(freeSlots) → 고른 칸 번호 / await ui.reveal(slot, num, {name, color, me}) / await ui.result([{name, color, num, me}]) / ui.close()
   sound(name): 'shuffle' | 'pick' | 'flip' | 'go' — 게임의 효과음 함수(소리 끄기 따름). 없으면 소리 없음. */
(function (W) {
  'use strict';
  const SRC = (document.currentScript && document.currentScript.src) || '';
  const BASE = SRC ? SRC.replace(/[^/]*$/, '') : '../assets/turnpick/';
  const T = { deal: 90, aiPick: 520, flip: 560, result: 1700 };

  const CSS = `
#tpk{position:fixed;inset:0;z-index:99990;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1.6vh;
  font-family:'Black Han Sans','Jua','Do Hyeon',sans-serif;color:#fff;-webkit-tap-highlight-color:transparent;user-select:none;
  background:radial-gradient(ellipse at 50% 45%,rgba(20,26,52,.55),rgba(4,6,14,.92) 75%);backdrop-filter:blur(3px);-webkit-backdrop-filter:blur(3px);
  opacity:0;transition:opacity .25s;padding:12px;box-sizing:border-box}
#tpk.on{opacity:1}
#tpk .tp-plate{position:relative;padding:8px 26px 10px;border-radius:14px;background:linear-gradient(#3b2a12,#1f1508);border:2px solid #e8b04a;
  box-shadow:0 4px 0 #000,inset 0 1px 0 rgba(255,230,160,.35);text-align:center}
#tpk .tp-t{font-size:clamp(20px,5.2vw,30px);color:#ffe6a6;text-shadow:0 2px 0 #000;letter-spacing:1px;white-space:nowrap}
#tpk .tp-s{font-family:'Jua','Do Hyeon',sans-serif;font-size:clamp(13px,3.4vw,17px);color:#d9c79c;margin-top:2px}
#tpk .tp-row{display:flex;gap:clamp(8px,2.6vw,18px);justify-content:center;align-items:flex-end;perspective:900px;min-height:calc(var(--cw)*1.46 + 14px);padding-bottom:34px;margin-top:12px}
#tpk .tp-c{position:relative;width:var(--cw);height:calc(var(--cw)*1.46);transform-style:preserve-3d;transition:transform .5s cubic-bezier(.2,.8,.25,1.15);
  cursor:default;border:0;padding:0;background:none;outline:none}
#tpk .tp-c .f,#tpk .tp-c .b{position:absolute;inset:0;backface-visibility:hidden;-webkit-backface-visibility:hidden;background-size:100% 100%;border-radius:8%;
  filter:drop-shadow(0 6px 8px rgba(0,0,0,.55))}
#tpk .tp-c .b{background-image:url(${BASE}back.webp)}
#tpk .tp-c .f{background-image:url(${BASE}front.webp);transform:rotateY(180deg);display:flex;align-items:center;justify-content:center}
#tpk .tp-c .n{font-size:calc(var(--cw)*.62);line-height:1;color:#7a4a10;text-shadow:0 2px 0 #fff3c8,0 -1px 0 rgba(90,50,0,.35)}
#tpk .tp-c.deal{animation:tpDeal .42s cubic-bezier(.2,.8,.25,1.1) both}
@keyframes tpDeal{0%{transform:translateY(-38vh) rotate(-14deg) scale(.6);opacity:0}100%{transform:none;opacity:1}}
#tpk .tp-c.can{cursor:pointer;animation:tpBob 1.6s ease-in-out infinite}
#tpk .tp-c.can:nth-child(2n){animation-delay:-.8s}
#tpk .tp-c.can::after{content:'';position:absolute;inset:-5px;border-radius:10%;box-shadow:0 0 0 3px rgba(255,214,110,.85),0 0 18px 4px rgba(255,190,60,.55);
  animation:tpGlow 1.2s ease-in-out infinite;pointer-events:none}
@keyframes tpBob{0%,100%{transform:translateY(0)}50%{transform:translateY(-7px)}}
@keyframes tpGlow{0%,100%{opacity:.45}50%{opacity:1}}
#tpk .tp-c.can:active{transform:translateY(2px) scale(.97)}
#tpk .tp-c.up{transform:translateY(-14px) rotateY(180deg)}
#tpk .tp-c.open{transform:rotateY(180deg)}
#tpk .tp-c.dim .f,#tpk .tp-c.dim .b{filter:brightness(.38) saturate(.6) drop-shadow(0 6px 8px rgba(0,0,0,.55));transition:filter .3s}
#tpk .tp-c.dim .tp-who{opacity:.45}
#tpk .tp-c.win{transform:rotateY(180deg) scale(1.12)}
#tpk .tp-c.win.up{transform:translateY(-14px) rotateY(180deg) scale(1.12)}
#tpk .tp-who{position:absolute;left:50%;top:calc(100% + 8px);transform:translateX(-50%);white-space:nowrap;font-family:'Jua','Do Hyeon',sans-serif;
  font-size:clamp(12px,3.3vw,16px);color:#fff;padding:3px 10px 4px;border-radius:9px;background:#141826;border:2px solid var(--pc,#8aa);box-shadow:0 2px 0 #000;
  opacity:0;transition:opacity .25s .35s;max-width:calc(var(--cw) + 30px);overflow:hidden;text-overflow:ellipsis}
#tpk .tp-who.me{background:#3a2a0a;color:#ffe6a6}
#tpk .tp-c.open .tp-who,#tpk .tp-c.up .tp-who{opacity:1}
#tpk .tp-c .tp-who{transform:translateX(-50%) rotateY(180deg)}
#tpk .tp-go{font-size:clamp(24px,6.5vw,38px);color:#ffe08a;text-shadow:0 3px 0 #6a3a08,0 6px 16px rgba(0,0,0,.7);opacity:0;transform:scale(.6);
  transition:opacity .25s,transform .35s cubic-bezier(.2,.8,.25,1.4);min-height:1.2em;text-align:center}
#tpk .tp-go.on{opacity:1;transform:none}
#tpk .tp-skip{font-family:'Jua',sans-serif;font-size:13px;color:#9aa3bf;opacity:0;transition:opacity .3s}
#tpk .tp-skip.on{opacity:1}
@media (prefers-reduced-motion:reduce){#tpk .tp-c,#tpk .tp-c.can{animation:none!important;transition:none!important}}
`;

  function css() {
    if (document.getElementById('tpkCss')) return;
    const st = document.createElement('style'); st.id = 'tpkCss'; st.textContent = CSS; document.head.appendChild(st);
  }
  const wait = ms => new Promise(r => setTimeout(r, ms));
  const esc = s => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  /* 그림 미리 받기 (처음 열 때 빈 카드가 보이지 않게) */
  const pre = ['back.webp', 'front.webp'].map(f => new Promise(r => { const i = new Image(); i.onload = i.onerror = r; i.src = BASE + f; }));

  function create(opt) {
    opt = opt || {};
    const n = Math.max(2, Math.min(8, opt.n || 2));
    const sound = typeof opt.sound === 'function' ? opt.sound : () => {};
    const fast = Boolean(opt.fast);
    css();
    const old = document.getElementById('tpk'); if (old) old.remove();
    const root = document.createElement('div'); root.id = 'tpk';
    const vw = Math.min(window.innerWidth, 900), vh = window.innerHeight;
    const cw = Math.max(64, Math.min(128, (vw - 40 - (n - 1) * 14) / n, (vh * (vh < vw ? 0.3 : 0.36)) / 1.46));
    root.style.setProperty('--cw', Math.floor(cw) + 'px');
    root.innerHTML = `<div class="tp-plate"><div class="tp-t">${esc(opt.title || '카드를 골라 순서를 정해요')}</div><div class="tp-s">${esc(opt.sub || '숫자가 작은 사람부터 시작해요')}</div></div>
      <div class="tp-row">${Array.from({ length: n }, (_, k) => `<button class="tp-c" data-k="${k}" aria-label="카드 ${k + 1}"><div class="b"></div><div class="f"><span class="n"></span></div><div class="tp-who"></div></button>`).join('')}</div>
      <div class="tp-go"></div><div class="tp-skip">화면을 누르면 바로 시작</div>`;
    document.body.appendChild(root);
    const cards = [...root.querySelectorAll('.tp-c')];
    let closed = false;
    const ready = (async () => {
      await Promise.race([Promise.all(pre), wait(1500)]);
      requestAnimationFrame(() => root.classList.add('on'));
      sound('shuffle');
      for (const c of cards) { c.classList.add('deal'); if (!fast) await wait(T.deal); }
      await wait(fast ? 120 : 380);
      cards.forEach(c => c.classList.remove('deal'));
    })();

    const ui = {
      root,
      ready,
      /* 사람이 고르기: free = 아직 아무도 안 고른 칸 번호들 */
      async waitPick(free) {
        await ready;
        if (closed) return free[0];
        return new Promise(res => {
          const on = cards.filter((c, k) => free.includes(k));
          on.forEach(c => c.classList.add('can'));
          const go = e => {
            const c = e.currentTarget; const k = +c.dataset.k;
            if (!free.includes(k)) return;
            e.preventDefault(); e.stopPropagation();
            on.forEach(x => { x.classList.remove('can'); x.removeEventListener('click', go); });
            sound('pick');
            res(k);
          };
          on.forEach(c => c.addEventListener('click', go));
        });
      },
      /* 카드 뒤집기 */
      async reveal(slot, num, who) {
        await ready;
        const c = cards[slot]; if (!c || closed) return;
        if (who && who.ai && !fast) await wait(T.aiPick);
        c.querySelector('.n').textContent = num;
        const w = c.querySelector('.tp-who');
        w.textContent = (who && who.name) || '';
        if (who && who.color) w.style.setProperty('--pc', who.color);
        if (who && who.me) w.classList.add('me');
        c.classList.add(who && who.me ? 'up' : 'open');
        sound('flip');
        await wait(fast ? 150 : T.flip);
      },
      /* 결과: list는 숫자 순서 [{name, color, num, me}] */
      async result(list) {
        await ready;
        if (closed) return;
        const first = list[0] || {};
        const go = root.querySelector('.tp-go');
        go.textContent = first.me ? '내가 먼저 시작!' : `${first.name || ''}부터 시작!`;
        cards.forEach(c => { const n = +c.querySelector('.n').textContent; c.classList.add(n === first.num ? 'win' : 'dim'); });
        requestAnimationFrame(() => go.classList.add('on'));
        root.querySelector('.tp-skip').classList.add('on');
        sound('go');
        await new Promise(res => {
          const t = setTimeout(res, fast ? 300 : T.result);
          root.addEventListener('click', () => { clearTimeout(t); res(); }, { once: true });
        });
      },
      close() {
        if (closed) return; closed = true;
        root.classList.remove('on');
        setTimeout(() => root.remove(), 260);
      },
    };
    return ui;
  }

  /* 한 번에: 사람(ai 아님)은 직접 고르고, 컴퓨터는 남은 카드 중 아무거나 */
  async function run(o) {
    const players = o.players || [];
    const rng = o.rng || Math.random;
    const n = players.length;
    const nums = Array.from({ length: n }, (_, k) => k + 1);
    for (let k = n - 1; k > 0; k--) { const j = Math.floor(rng() * (k + 1)); [nums[k], nums[j]] = [nums[j], nums[k]]; }
    const ui = create({ n, sound: o.sound, title: o.title, sub: o.sub, fast: o.fast });
    const takenBy = Array(n).fill(-1);
    const num = {};
    /* 사람 먼저 고르고 컴퓨터는 그다음 */
    const seq = players.map((p, i) => i).sort((a, b) => (players[a].ai ? 1 : 0) - (players[b].ai ? 1 : 0));
    try {
      for (const i of seq) {
        const free = takenBy.map((v, k) => v < 0 ? k : -1).filter(k => k >= 0);
        let slot = players[i].ai ? free[Math.floor(rng() * free.length)] : await ui.waitPick(free);
        if (!free.includes(slot)) slot = free[0];
        takenBy[slot] = i; num[i] = nums[slot];
        await ui.reveal(slot, nums[slot], players[i]);
      }
      const order = players.map((p, i) => i).sort((a, b) => num[a] - num[b]);
      await ui.result(order.map(i => Object.assign({}, players[i], { num: num[i] })));
      return { order, num };
    } finally { ui.close(); }
  }

  W.TurnPick = { create, run, base: BASE };
})(window);
