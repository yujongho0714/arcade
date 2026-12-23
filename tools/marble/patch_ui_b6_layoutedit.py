"""조작판 위치·크기를 종호 님이 직접 정하는 편집 화면 (2026-12-23 종호 님: "내가 직접 조정하게 해줘 너가 그거보고 해주면 되잖아 위치 이런 건 내가 정할 수 있게하자 크기나")
- 일시정지 메뉴에 '조작판 위치' 단추 → 게임이 멈춘 채로 게이지 막대·ROLL·홀·짝이 보이고, 손가락으로 끌어 옮기고 '작게/크게'로 크기 조절
- 값은 공원 크기 기준 비율이라 폰 크기가 달라도 같은 자리에 옴. '저장'하면 이 폰에 바로 적용, '보내기'는 값 글자를 복사(채팅에 붙여 주시면 모두에게 기본값으로 넣음)
- 기본값 MB.LAYOUT_DEF (지금 배포된 자리)
사용: python3 -I patch_ui_b6_layoutedit.py <html>"""
import sys
P = sys.argv[1]; s = open(P, encoding='utf-8').read()
assert 'MB._layoutEdit' not in s, '이미 적용됨'
assert 'MB._landFix = true' in s, 'b5 먼저'

CSS = r'''
/* ===== 조작판 위치·크기: 비율 변수로 (편집 화면에서 바꿈) ===== */
body.myRoll{--rbw:max(48px, calc(var(--pw) * var(--rbs, .16)))!important;--obw:max(48px, calc(var(--pw) * var(--obs, .14)))!important}
body.myRoll #gauge{left:calc(var(--mx) + var(--pw) * var(--gbx, 0))!important;width:calc(var(--pw) * var(--gbw, .5))!important;top:calc(var(--pcy) + var(--ph) * var(--gby, -.22) - var(--pw) * var(--gbw, .5) * .095)!important}
body.myRoll #gBar{border-left-width:calc(var(--pw) * var(--gbw, .5) * .10)!important;border-right-width:calc(var(--pw) * var(--gbw, .5) * .10)!important}
body.myRoll #rollBtn{left:calc(var(--mx) + var(--pw) * var(--rbx, 0))!important;top:calc(var(--pcy) + var(--ph) * var(--rby, .20))!important}
body.myRoll #oddBtn{left:calc(var(--mx) + var(--pw) * var(--odx, -.19))!important;top:calc(var(--pcy) + var(--ph) * var(--ody, .20))!important}
body.myRoll #evenBtn{left:calc(var(--mx) + var(--pw) * var(--evx, .19))!important;top:calc(var(--pcy) + var(--ph) * var(--evy, .20))!important}
/* 편집 화면 */
body.lyEdit #gauge,body.lyEdit #rollBtn,body.lyEdit #oddBtn,body.lyEdit #evenBtn{visibility:visible!important;pointer-events:auto!important;cursor:move;touch-action:none}
body.lyEdit .lySel{outline:3px dashed #ffd54a!important;outline-offset:4px}
#lyBar{display:none}
body.lyEdit #lyBar{display:flex;position:fixed;left:50%;bottom:calc(env(safe-area-inset-bottom) + 6px);transform:translateX(-50%);z-index:99980;gap:6px;align-items:center;padding:8px 10px;
 border-style:solid;border-width:12px 14px 16px;border-color:transparent;border-image:url(art/ui/k_panel_grey_a01.png) 24 28 32 fill / 12px 14px 16px stretch}
#lyBar button{min-width:64px;min-height:48px;padding:0 12px;white-space:nowrap;border:0;border-radius:14px;background:url(art/a/btn_cream_a01.webp) center/100% 100% no-repeat;color:#5a3a12;font-size:14px;font-weight:900}
#lyBar button.go{background-image:url(art/a/btn_pink_a01.webp);color:#fff}
#lyBar b{color:#2b2644;font-size:15px;min-width:70px;text-align:center}
#lyCode{display:none}
body.lyEdit #lyCode.on{display:block;position:fixed;left:50%;top:10px;transform:translateX(-50%);z-index:99981;background:#fffaf0;color:#2b2644;border-radius:12px;padding:8px 12px;font:700 13px/1.4 monospace;max-width:92vw;word-break:break-all;user-select:all}
'''
i = s.rindex('</style>'); s = s[:i] + CSS + s[i:]

JS = r'''
  MB._layoutEdit = true;
  MB.LAYOUT_DEF = { gbx: 0, gby: -.22, gbw: .50, rbx: 0, rby: .20, rbs: .16, odx: -.19, ody: .20, evx: .19, evy: .20, obs: .14 };
  MB.layoutGet = () => { let L = {}; try { L = JSON.parse(localStorage.getItem('mb_layout') || '{}') || {}; } catch (e) {} return Object.assign({}, MB.LAYOUT_DEF, L); };
  MB.layoutApply = L => { const st = document.body.style; for (const k of Object.keys(MB.LAYOUT_DEF)) st.setProperty('--' + k, String(+(+L[k]).toFixed(3))); };
  { const boot = () => {
      MB.layoutApply(MB.layoutGet());
      const cam = document.getElementById('camBtn');
      if (cam && !document.getElementById('lyBtn')) { const b = document.createElement('button'); b.id = 'lyBtn'; b.type = 'button'; b.textContent = '조작판 위치'; cam.insertAdjacentElement('afterend', b); b.onclick = () => { try { MB.cur && MB.cur.ui && MB.cur.ui.closeMenu && MB.cur.ui.closeMenu(); } catch (e) {} setTimeout(() => MB.layoutEdit(), 60); }; }
      const bar = document.createElement('div'); bar.id = 'lyBar';
      bar.innerHTML = '<button type="button" data-a="small">작게</button><b id="lyName">고르세요</b><button type="button" data-a="big">크게</button><button type="button" data-a="reset">처음대로</button><button type="button" data-a="send">보내기</button><button type="button" class="go" data-a="done">저장</button>';
      const code = document.createElement('div'); code.id = 'lyCode';
      document.body.appendChild(bar); document.body.appendChild(code);
      let L = MB.layoutGet(), sel = null, drag = null, wasRoll = false;
      const IDS = { gauge: ['게이지', 'gbx', 'gby', 'gbw'], rollBtn: ['ROLL', 'rbx', 'rby', 'rbs'], oddBtn: ['홀', 'odx', 'ody', 'obs'], evenBtn: ['짝', 'evx', 'evy', 'obs'] };
      const num = v => parseFloat(getComputedStyle(document.body).getPropertyValue(v)) || 1;
      const pick = id => { document.querySelectorAll('.lySel').forEach(e => e.classList.remove('lySel')); sel = id; const e = document.getElementById(id); if (e) e.classList.add('lySel'); document.getElementById('lyName').textContent = IDS[id][0]; };
      const own = e => { for (const id of Object.keys(IDS)) { const el = document.getElementById(id); if (el && (el === e || el.contains(e))) return id; } return null; };
      const onDown = ev => { if (!document.body.classList.contains('lyEdit')) return; const id = own(ev.target); if (!id) return; ev.preventDefault(); ev.stopPropagation(); pick(id);
        drag = { id, x: ev.clientX, y: ev.clientY, bx: L[IDS[id][1]], by: L[IDS[id][2]] }; };
      const onMove = ev => { if (!drag) return; ev.preventDefault(); const [, kx, ky] = IDS[drag.id];
        L[kx] = Math.max(-.6, Math.min(.6, drag.bx + (ev.clientX - drag.x) / num('--pw'))); L[ky] = Math.max(-.6, Math.min(.6, drag.by + (ev.clientY - drag.y) / num('--ph'))); MB.layoutApply(L); };
      const onUp = () => { drag = null; };
      const block = ev => { if (document.body.classList.contains('lyEdit') && own(ev.target)) { ev.preventDefault(); ev.stopPropagation(); } };
      addEventListener('pointerdown', onDown, true); addEventListener('pointermove', onMove, { capture: true, passive: false }); addEventListener('pointerup', onUp, true); addEventListener('pointercancel', onUp, true);
      addEventListener('click', block, true);
      bar.onclick = ev => { const a = ev.target.closest('button'); if (!a) return; const k = a.dataset.a;
        if ((k === 'small' || k === 'big') && sel) { const sk = IDS[sel][3]; L[sk] = Math.max(.08, Math.min(.9, L[sk] * (k === 'big' ? 1.08 : 1 / 1.08))); MB.layoutApply(L); }
        if (k === 'reset') { L = Object.assign({}, MB.LAYOUT_DEF); MB.layoutApply(L); }
        if (k === 'send') { const t = '마블조작판 ' + Object.keys(MB.LAYOUT_DEF).map(x => x + '=' + (+L[x]).toFixed(3)).join(','); code.textContent = t; code.classList.add('on'); try { navigator.clipboard && navigator.clipboard.writeText(t); } catch (e) {} MB.toast && MB.toast('값을 복사했어요. 채팅에 붙여 주세요'); }
        if (k === 'done') { try { localStorage.setItem('mb_layout', JSON.stringify(L)); } catch (e) {} MB.layoutEnd(); } };
      MB.layoutEdit = () => { L = MB.layoutGet(); wasRoll = document.body.classList.contains('myRoll'); document.body.classList.add('lyEdit', 'myRoll'); MB.setPaused && MB.setPaused(true); code.classList.remove('on'); pick('gauge'); };
      MB.layoutEnd = () => { document.body.classList.remove('lyEdit'); if (!wasRoll) document.body.classList.remove('myRoll'); document.querySelectorAll('.lySel').forEach(e => e.classList.remove('lySel')); code.classList.remove('on'); MB.setPaused && MB.setPaused(false); };
    };
    if (document.body) boot(); else addEventListener('DOMContentLoaded', boot); }
'''
a = "  MB._landFix = true;\n"
assert s.count(a) == 1
s = s.replace(a, a + JS)
open(P, 'w', encoding='utf-8').write(s); print('ok')
