"""캐릭터 능력 규칙: 새 캐릭터 창(시안 B 목록형) + 새 그림 연결 - marble/index.html (patch_ui 뒤)
2026-12-20 종호 님 선택 "캐릭터창은 b". 그림은 marble/bi/ (제미나이 나노바나나3)."""
import sys
path = sys.argv[1]
s = open(path, encoding='utf-8').read()

def rep(a, b, count=1):
    global s
    n = s.count(a)
    assert n == count, (n, a[:120])
    s = s.replace(a, b)

# 1. 새 그림: 임시로 빌려 쓰던 옛 캐릭터 그림 대신 marble/bi/<이름>.webp
rep("""id: c.id, name: c.name, tier: c.type + '형', role: c.concept, color: c.color, img: base.img, builtin: true,""",
    """id: c.id, name: c.name, tier: c.type + '형', role: c.concept, color: c.color, img: 'bi/' + c.id.slice(3) + '.webp', builtin: true, icons: [1, 2, 3, 4].map(n => 'bi/' + c.id.slice(3) + '_' + n + '.webp'),""")

# 2. 화면 모양
CSS = r"""
<style id="biWinCss">
/* ===== 캐릭터 능력 규칙 전용 캐릭터 창 (시안 B 목록형, 2026-12-20) ===== */
#biWin{position:fixed;inset:0;z-index:900;color:#fff;font-family:var(--font);overflow:hidden;background:#0b0d16}
#biWin.hidden{display:none}
#biWin .bw-bg{position:absolute;inset:0;background:url(bi/bg.webp) center/cover;filter:brightness(.5) saturate(1.1)}
#biWin .bw-vign{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 32%,rgba(0,0,0,0) 30%,rgba(5,6,12,.88) 86%)}
#biWin .bw-wrap{position:relative;height:100%;display:flex;flex-direction:column;gap:8px;padding:10px 12px calc(10px + env(safe-area-inset-bottom));max-width:560px;margin:0 auto}
#biWin .bw-top{display:flex;align-items:center;gap:10px;flex:none}
#biWin .bw-back{width:48px;height:48px;border-radius:14px;border:0;background:linear-gradient(#ffd36b,#e89a1d);box-shadow:inset 0 -4px 0 #a8620c,0 3px 0 #5a3305;display:grid;place-items:center;cursor:pointer}
#biWin .bw-back:active{transform:translateY(2px);box-shadow:inset 0 -2px 0 #a8620c,0 1px 0 #5a3305}
#biWin .bw-ttl{font-size:21px;font-weight:900;text-shadow:0 2px 0 #000}
#biWin .bw-strip{display:flex;gap:6px;overflow-x:auto;flex:none;padding:2px 1px 4px;scrollbar-width:none}
#biWin .bw-strip::-webkit-scrollbar{display:none}
#biWin .bw-sl{flex:none;width:54px;height:54px;border-radius:12px;background:linear-gradient(#2c3150,#191c30);border:2px solid #3a4160;overflow:hidden;position:relative;cursor:pointer;padding:0}
#biWin .bw-sl img{position:absolute;width:150%;left:-25%;top:-6%;pointer-events:none}
#biWin .bw-sl.on{border-color:#ffd36b;box-shadow:0 0 0 2px rgba(255,211,107,.35)}
#biWin .bw-hero{position:relative;flex:none;height:212px}
#biWin .bw-hero img{position:absolute;left:0;bottom:0;height:100%;max-width:60%;object-fit:contain;object-position:left bottom;filter:drop-shadow(0 8px 10px rgba(0,0,0,.6));cursor:pointer}
#biWin .bw-hero img.pop{animation:bwPop .45s ease-out}
@keyframes bwPop{0%{transform:scale(.9) translateY(10px)}60%{transform:scale(1.04)}100%{transform:none}}
#biWin .bw-info{position:absolute;right:2px;top:12px;width:48%;text-align:right}
#biWin .bw-plate{display:inline-block;padding:6px 14px;border-radius:12px;background:linear-gradient(#3a2a12,#221707);border:2px solid #e8b04a;box-shadow:0 3px 0 #000;font-size:22px;font-weight:900;color:#ffe6a6}
#biWin .bw-type{display:inline-block;margin-top:8px;font-size:13px;font-weight:900;padding:3px 10px;border-radius:999px;color:#2a1a00}
#biWin .bw-con{margin-top:9px;font-size:13px;line-height:1.45;color:#ece5d2;font-weight:700;word-break:keep-all}
#biWin .bw-list{display:flex;flex-direction:column;gap:6px;flex:1;min-height:0;overflow-y:auto}
#biWin .bw-ab{display:flex;gap:10px;align-items:center;background:linear-gradient(180deg,rgba(22,24,40,.93),rgba(12,13,24,.96));border-radius:14px;padding:7px 8px;border:2px solid var(--c);box-shadow:0 3px 0 rgba(0,0,0,.6)}
#biWin .bw-ab img{width:56px;height:56px;flex:none}
#biWin .bw-ab .k{font-size:11px;font-weight:900;color:var(--c)}
#biWin .bw-ab .t{font-size:15px;font-weight:900}
#biWin .bw-ab .d{font-size:12.5px;color:#d6d8e6;line-height:1.3;margin-top:1px;word-break:keep-all}
#biWin .bw-fq{flex:none;font-size:12px;font-weight:900;padding:4px 8px;border-radius:8px;background:#fff1c9;color:#4a3200;box-shadow:0 2px 0 #8a6a20}
#biWin .bw-common{display:flex;gap:6px;flex:none}
#biWin .bw-cm{flex:1;text-align:center;background:rgba(10,12,22,.82);border:1.5px solid #3a4160;border-radius:10px;padding:5px 2px}
#biWin .bw-cm i{display:block;font-style:normal;font-size:10.5px;color:#aab0cc;font-weight:700}
#biWin .bw-cm b{font-size:12.5px;color:#9ff0b8}
#biWin .bw-go{flex:none;height:56px;border:0;border-radius:16px;font-size:19px;font-weight:900;color:#3a1d00;background:linear-gradient(#ffe17a,#f5a623);box-shadow:inset 0 -5px 0 #c26f0a,0 4px 0 #4a2a04;cursor:pointer;font-family:inherit}
#biWin .bw-go:active{transform:translateY(3px);box-shadow:inset 0 -3px 0 #c26f0a,0 1px 0 #4a2a04}
/* 폰 가로: 왼쪽 캐릭터, 오른쪽 능력 */
@media (orientation:landscape) and (max-height:560px){
  #biWin .bw-wrap{max-width:none;display:grid;grid-template-columns:minmax(300px,42%) 1fr;grid-template-rows:auto auto 1fr auto;column-gap:14px;row-gap:6px;padding:8px 14px calc(8px + env(safe-area-inset-bottom))}
  #biWin .bw-top{grid-column:1;grid-row:1}
  #biWin .bw-strip{grid-column:1;grid-row:2}
  #biWin .bw-hero{grid-column:1;grid-row:3;height:auto;min-height:0}
  #biWin .bw-list{grid-column:2;grid-row:1/4}
  #biWin .bw-common{grid-column:1;grid-row:4}
  #biWin .bw-go{grid-column:2;grid-row:4;height:50px}
  #biWin .bw-top .bw-ttl{font-size:18px}
  #biWin .bw-back{width:44px;height:44px}
  #biWin .bw-sl{width:46px;height:46px}
  #biWin .bw-con{display:none}
}
@media (prefers-reduced-motion:reduce){#biWin .bw-hero img.pop{animation:none}}
/* 메인화면: 캐릭터 능력 규칙이면 아이템 칸 대신 능력 그림 */
.nm-hero-eq-slot.bi-ab .s-ico img{width:34px;height:34px;display:block}
</style>
"""
rep("""</head>""", CSS + """</head>""")

HTML = """  <!-- ==================== 캐릭터 능력 규칙 전용 캐릭터 창 (시안 B) ==================== -->
  <div id="biWin" class="hidden" role="dialog" aria-label="캐릭터 고르기">
    <div class="bw-bg"></div><div class="bw-vign"></div>
    <div class="bw-wrap">
      <div class="bw-top">
        <button class="bw-back" id="biWinBack" aria-label="돌아가기"><svg viewBox="0 0 24 24" width="24" height="24"><path d="M15 5l-7 7 7 7" stroke="#5a3305" stroke-width="3.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg></button>
        <div class="bw-ttl">캐릭터</div>
      </div>
      <div class="bw-strip" id="biStrip"></div>
      <div class="bw-hero"><img id="biHeroImg" alt=""><div class="bw-info"><div class="bw-plate" id="biName"></div><br><span class="bw-type" id="biType"></span><div class="bw-con" id="biCon"></div></div></div>
      <div class="bw-list" id="biList"></div>
      <div class="bw-common" id="biCommon"></div>
      <button class="bw-go" id="biGo">이 캐릭터로 시작</button>
    </div>
  </div>

  <!-- ==================== 2. 별도 창: [행운 아이템"""
rep("""  <!-- ==================== 2. 별도 창: [행운 아이템""", HTML)

JS = """  /* ===== 캐릭터 능력 규칙 전용 캐릭터 창 (시안 B, 2026-12-20) =====
     공통 능력 말: 90%·80%·70% → 자주, 50% → 반반 (BI_WORD에서 바꿈) */
  const BI_WORD = v => v >= 0.95 ? '항상' : v >= 0.65 ? '자주' : v >= 0.45 ? '반반' : '가끔';
  function renderBiWin(pop) {
    fixPickedForRule();
    const ch = MB.CHARS[picked];
    if (!ch || !ch.builtin) return;
    $('biStrip').innerHTML = ruleChars().map(c => `<button class="bw-sl${c.id === picked ? ' on' : ''}" data-bi="${c.id}" aria-label="${c.name}"><img src="${c.img}" alt=""></button>`).join('');
    $('biStrip').querySelectorAll('[data-bi]').forEach(b => b.onclick = () => { picked = b.dataset.bi; MB.sfx('skill'); renderBiWin(true); renderDeckPreview(); });
    const on = $('biStrip').querySelector('.on'); if (on && on.scrollIntoView) try { on.scrollIntoView({ block: 'nearest', inline: 'center' }); } catch (e) {}
    const img = $('biHeroImg'); img.src = ch.img; img.alt = ch.name;
    if (pop) { img.classList.remove('pop'); void img.offsetWidth; img.classList.add('pop'); }
    $('biName').textContent = ch.name;
    $('biType').textContent = ch.tier; $('biType').style.background = ch.color;
    $('biCon').textContent = ch.role || '';
    $('biList').innerHTML = (ch.skills4 || []).map((k, n) => `<div class="bw-ab" style="--c:${MB.BI_SLOTS[n][1]}"><img src="${ch.icons[n]}" alt=""><div style="flex:1;min-width:0"><div class="k">${MB.BI_SLOTS[n][0]}</div><div class="t">${k[0]}</div><div class="d">${k[1]}</div></div>${k[2] ? `<span class="bw-fq">${k[2]}</span>` : ''}</div>`).join('');
    const B = MB.BUILTIN;
    $('biCommon').innerHTML = [['주사위 조절', B.diceHuman.HIT], ['무인도 탈출', B.island], ['공격 막기', B.nullify], ['천사 무력화', B.tear]]
      .map(([t, v]) => `<div class="bw-cm"><i>${t}</i><b>${BI_WORD(v)}</b></div>`).join('');
  }
  function openBiWin() {
    $('itemWin').classList.add('hidden');
    $('startModal').classList.add('hidden');
    $('charWin').classList.add('hidden');
    $('biWin').classList.remove('hidden');
    renderBiWin(true);
  }
  $('biWinBack').onclick = () => { MB.sfx('click'); $('biWin').classList.add('hidden'); renderDeckPreview(); };
  $('biGo').onclick = () => { $('biWin').classList.add('hidden'); openStartModal(); };
  $('biHeroImg').onclick = () => { MB.sfx('skill'); renderBiWin(true); };

  function openCharWin() {
    MB.sfx('click');
    if (selectedRule === 'builtin') { fixPickedForRule(); openBiWin(); return; }"""
rep("""  function openCharWin() {
    MB.sfx('click');""", JS)

# 3. 메인화면: 캐릭터 능력 규칙이면 아이템 4칸 자리에 능력 그림 4개
rep("""    $('eqItemSlots').innerHTML = mainEqHtml;""", """    if (ch.builtin && ch.icons) {
      mainEqHtml = ch.skills4.map((k, n) => `<div class="nm-hero-eq-slot bi-ab" title="${k[0]}: ${k[1]}"><div class="s-ico"><img src="${ch.icons[n]}" alt=""></div><b>${k[0]}</b></div>`).join('');
    }
    $('eqItemSlots').innerHTML = mainEqHtml;""")
rep("""    $('eqItemSlots').querySelectorAll('.nm-hero-eq-slot').forEach(el => {
      el.onclick = () => openItemWin('item');
    });""", """    $('eqItemSlots').querySelectorAll('.nm-hero-eq-slot').forEach(el => {
      el.onclick = () => (ch.builtin ? openCharWin() : openItemWin('item'));
    });""")

open(path, 'w', encoding='utf-8').write(s)
print('ok charwin')

# 4. 캐릭터 능력 규칙이면 아이템·보조능력·추천장착 버튼 숨김 (아이템 고르기 없음, 12/20 "아이템 끼면 헷갈려")
s = open(path, encoding='utf-8').read()
rep("""  function renderDeckPreview() {
    const ch = MB.CHARS[picked] || MB.CHARS.watson;""", """  function renderDeckPreview() {
    const ch = MB.CHARS[picked] || MB.CHARS.watson;
    ['navOpenItem', 'navOpenSub', 'rNavItem', 'rNavRec', 'cwSideRecBtn', 'charWinRecBtn'].forEach(id => { const el = $(id); if (el) el.style.display = ch.builtin ? 'none' : ''; });""")
open(path, 'w', encoding='utf-8').write(s)
print('ok charwin2')
