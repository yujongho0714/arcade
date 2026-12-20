"""내장형 모드 로비 UI - marble/index.html (patch_engine, patch_chars 뒤)"""
import sys
path = sys.argv[1]
s = open(path, encoding='utf-8').read()

def rep(a, b, count=1):
    global s
    n = s.count(a)
    assert n == count, (n, a[:120])
    s = s.replace(a, b)

# 강제 인수: 사람은 할지 물어봄 (AI는 acquire 판단 사용)
rep("""      const owner = this.players[x.owner];
      const cost = this.acquireCost(x, p);
      await this.emit('skill', { p: p.idx, icon: '🤝', kind: 'takeover'""", """      const owner = this.players[x.owner];
      const cost = this.acquireCost(x, p);
      const yes = await this.ask(p, 'acquire', { tile: x.i, cost, lv: x.lv });
      if (!yes || p.money < cost || x.owner !== owner.idx) return;
      await this.emit('skill', { p: p.idx, icon: '🤝', kind: 'takeover'""")

# 시작 설정 창 맨 위: 규칙 고르기
rep("""      <h2>🎲 게임 시작 설정 (맵 & 대결 인원 선택)</h2>
""", """      <h2>🎲 게임 시작 설정 (맵 & 대결 인원 선택)</h2>

      <div>
        <div style="font-size:13px;font-weight:900;color:#fde047;margin-bottom:6px;">규칙</div>
        <div class="nm-mode-cards" id="ruleBar" style="grid-template-columns:repeat(2,1fr);">
          <div class="nm-mode-card" data-rule="builtin">
            <b>캐릭터 능력</b>
            <small>아이템 없이 캐릭터마다 능력 4개 (공격·인수·건설·이동)</small>
          </div>
          <div class="nm-mode-card" data-rule="items">
            <b>아이템 장착</b>
            <small>기존 방식 · 행운아이템 4칸 + 보조능력</small>
          </div>
        </div>
        <div id="ruleDesc" style="margin-top:6px;font-size:11px;line-height:1.45;color:#e2e8f0;background:rgba(0,0,0,.3);border-radius:8px;padding:6px 9px;"></div>
      </div>
""")

# 규칙 상태 + 캐릭터 필터
rep("""  let charFilter = 'all', itemFilter = 'all';""", """  let charFilter = 'all', itemFilter = 'all';
  let selectedRule = 'builtin';
  try { const r = localStorage.getItem('mb_rule'); if (r === 'builtin' || r === 'items') selectedRule = r; } catch (e) {}
  const ruleChars = () => Object.values(MB.CHARS).filter(c => (selectedRule === 'builtin') === Boolean(c.builtin));
  const fixPickedForRule = () => { if (!ruleChars().some(c => c.id === picked)) picked = ruleChars()[0].id; };""")

rep("""    Object.values(MB.CHARS).forEach((ch, idx) => {
      if (charFilter !== 'all' && CHAR_CAT[ch.id] !== charFilter) return;""", """    fixPickedForRule();
    ruleChars().forEach((ch, idx) => {
      if (selectedRule !== 'builtin' && charFilter !== 'all' && CHAR_CAT[ch.id] !== charFilter) return;""")

rep("""  $('modeBar').querySelectorAll('[data-mode]').forEach(bt => {
    bt.onclick = () => {""", """  function renderRuleBar() {
    $('ruleBar').querySelectorAll('[data-rule]').forEach(x => x.classList.toggle('sel', x.dataset.rule === selectedRule));
    const B = MB.BUILTIN;
    $('ruleDesc').innerHTML = selectedRule === 'builtin'
      ? `모두 같은 기본 능력: 주사위 컨트롤 ${Math.round(B.diceHuman.HIT * 100)}%(AI ${Math.round(B.diceAI * 100)}%) · 무인도 탈출 ${Math.round(B.island * 100)}% · 상대 공격 방어 ${Math.round(B.nullify * 100)}% · 천사카드 무력화 ${Math.round(B.tear * 100)}%<br>캐릭터 능력은 캐릭터 고르기 창에서 확인`
      : '행운아이템 4칸과 보조능력 2칸을 직접 골라 끼우는 기존 방식';
  }
  $('ruleBar').querySelectorAll('[data-rule]').forEach(bt => {
    bt.onclick = () => {
      selectedRule = bt.dataset.rule; MB.sfx('click');
      try { localStorage.setItem('mb_rule', selectedRule); } catch (e) {}
      fixPickedForRule(); renderRuleBar(); renderChars(); renderDeckPreview();
    };
  });

  $('modeBar').querySelectorAll('[data-mode]').forEach(bt => {
    bt.onclick = () => {""")

rep("""  function openStartModal() {
    MB.sfx('click');
    renderDeckPreview();""", """  function openStartModal() {
    MB.sfx('click');
    fixPickedForRule();
    renderRuleBar();
    renderDeckPreview();""")

# 시작: 규칙 전달, 상대도 같은 규칙 캐릭터에서
rep("""    start(picked, selectedMode, pickedItems, selectedMap, pickedSubs, buyAngel);
  };""", """    fixPickedForRule();
    start(picked, selectedMode, pickedItems, selectedMap, pickedSubs, buyAngel);
  };""")
rep("""    const allIds = Object.keys(MB.CHARS);
    const others = allIds.filter(id => id !== mine);""", """    const isBuiltin = Boolean(MB.CHARS[mine] && MB.CHARS[mine].builtin);
    const allIds = Object.keys(MB.CHARS).filter(id => Boolean(MB.CHARS[id].builtin) === isBuiltin);
    const others = allIds.filter(id => id !== mine);""")
rep("""    game = new MB.Game({ chars, mode: mode || '1v1', items: items || pickedItems,""",
    """    if (isBuiltin) { const pool = others.slice(); chars.length = 1; while (chars.length < count && pool.length) chars.push(pool.splice(Math.floor(Math.random() * pool.length), 1)[0]); }
    game = new MB.Game({ builtin: isBuiltin, chars, mode: mode || '1v1', items: items || pickedItems,""")

# 출전 캐릭터 줄: 내장형이면 아이템 대신 능력 표시
rep("""      $('smItemCount').textContent = `${pickedItems.length}/4`;""",
    """      $('smItemCount').textContent = selectedRule === 'builtin' ? '없음' : `${pickedItems.length}/4`;""")

open(path, 'w', encoding='utf-8').write(s)
print('ok ui')

s = open(path, encoding='utf-8').read()
rep("""        `<div style="margin-top:6px;padding-top:5px;border-top:1px dashed rgba(255,226,122,.35);color:#fde047;"><b>💡 맞춤 추천 세팅:</b> ${rec.reason}</div>`;
""", """        (ch.builtin ? `<div style="margin-top:6px;padding-top:5px;border-top:1px dashed rgba(255,226,122,.35);color:#fde047;"><b>${ch.tier}</b> · 아이템 없이 이 능력 2개로 싸워요</div>`
          : `<div style="margin-top:6px;padding-top:5px;border-top:1px dashed rgba(255,226,122,.35);color:#fde047;"><b>💡 맞춤 추천 세팅:</b> ${rec.reason}</div>`);
""")
rep("""      const stVals = rec.stats || [85, 78, 60, 85, 95, 112, 102];
      $('cwStatRows').innerHTML = statLabels.map(([lb, bonus], idx) => {""", """      const stVals = rec.stats || [85, 78, 60, 85, 95, 112, 102];
      if (ch.builtin) {
        const B = MB.BUILTIN;
        $('cwStatRows').innerHTML = [['주사위 컨트롤', `${Math.round(B.diceHuman.HIT * 100)}%`], ['무인도 탈출', `${Math.round(B.island * 100)}%`], ['상대 공격 방어', `${Math.round(B.nullify * 100)}%`], ['천사카드 무력화', `${Math.round(B.tear * 100)}%`]]
          .map(([lb, v]) => `<div class="nm-stat-row"><span>${lb}</span><div class="nm-stat-bar"><div class="g-base" style="width:${parseInt(v, 10) * 0.72}%"></div></div><span class="nm-stat-val">${v}</span></div>`).join('')
          + '<div style="font-size:11px;color:#cbd5e1;margin-top:4px;">모든 캐릭터 공통</div>';
      } else
      $('cwStatRows').innerHTML = statLabels.map(([lb, bonus], idx) => {""")
rep("""        $('monoAlert').textContent = '파산 & 독점: 비눗방울 · 블랙홀 · 재벌문서(x80) · 라인도약';""",
    """        $('monoAlert').textContent = g.builtin ? '캐릭터 능력 규칙 · 아이템 없음' : '파산 & 독점: 비눗방울 · 블랙홀 · 재벌문서(x80) · 라인도약';""")
open(path, 'w', encoding='utf-8').write(s)
print('ok ui2')

s = open(path, encoding='utf-8').read()
rep("""      $('cwSkillBox').innerHTML = `<div><b>★ 고유 스킬 1:</b> ${ch.skill}</div>` +""",
    """      if (ch.builtin && ch.skills4) {
        $('cwSkillBox').innerHTML = ch.skills4.map((k, n) => `<div style="display:flex;gap:8px;align-items:center;margin:5px 0;"><span style="flex:none;min-width:52px;text-align:center;padding:3px 6px;border-radius:6px;font-size:12px;font-weight:900;color:#fff;background:${MB.BI_SLOTS[n][1]};">${MB.BI_SLOTS[n][0]}</span><span style="flex:1;font-size:14px;line-height:1.35;"><b>${k[0]}</b><br>${k[1]}</span>${k[2] ? `<span style="flex:none;font-size:12px;font-weight:900;color:#fde047;border:1px solid rgba(253,224,71,.5);border-radius:999px;padding:2px 8px;">${k[2]}</span>` : ''}</div>`).join('')
          + `<div style="margin-top:6px;padding-top:5px;border-top:1px dashed rgba(255,226,122,.35);color:#fde047;"><b>${ch.tier}</b> · 아이템 없이 이 능력 4개로 싸워요</div>`;
      } else
      $('cwSkillBox').innerHTML = `<div><b>★ 고유 스킬 1:</b> ${ch.skill}</div>` +""")
open(path, 'w', encoding='utf-8').write(s)
print('ok ui3')

s = open(path, encoding='utf-8').read()
rep("""          const icons = p.items.map(id =>""", """          const icons = (g.builtin ? [] : p.items).map(id =>""")
open(path, 'w', encoding='utf-8').write(s)
print('ok ui4')
