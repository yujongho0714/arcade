"""모두의마블 시연 글자·컷인 마무리 (patch_ui_a9b_text 뒤) - 2026-12-21
GPT 결과검수(73e44b9): 빈 금색 동그라미, 2D 대체 시연 이모지, 시연 대본의 틀린 능력 설명.
- 컷인: 그림이 없으면 동그라미(.citem)를 아예 지움
- 2D 시연: 주사위 글자·단계 글자·설명·컷인 글자 MB.noEmo
- 대본 고침: 뇌온 1.5배 → 1.32배, 모루 '방문할 때마다' → 이미 2배면 그대로, 루핀 '즉시' → 85%, 공방 → 공격 막기
- 이름 앞 등급 'S·S+' 빼고 받침에 맞게 조사 고침
사용: python3 -I patch_ui_a9c_theater.py marble/index.html
"""
import sys
path = sys.argv[1]
s = open(path, encoding='utf-8').read()
assert 'MB._citemFix' not in s, 'already patched'
assert 'MB.pictureFor' in s, 'patch_ui_a9b_text 먼저'


def rep(a, b, count=1):
    global s
    n = s.count(a)
    assert n == count, (n, a[:120])
    s = s.replace(a, b)

# 컷인 동그라미: 그림 없으면 지우기
rep("""      const r = oc.call(this, pIdx, MB.noEmo(title), MB.noEmo(sub), pic ? `<img src="${pic}" alt="" style="width:100%;height:100%;object-fit:contain">` : ' ');
      return r; };""", """      const r = oc.call(this, pIdx, MB.noEmo(title), MB.noEmo(sub), pic ? `<img src="${pic}" alt="" style="width:100%;height:100%;object-fit:contain">` : ' ');
      if (!pic) { const c = document.querySelector('#cutinWrap .citem'); if (c) c.remove(); }
      return r; };
  MB._citemFix = true;""")
# 2D 시연 글자
rep("""        diceBox.textContent = st.dice || `🎬 ${st.tag}`;""", """        diceBox.textContent = MB.noEmo(st.dice || st.tag);""")
rep("""        narr.innerHTML = `<span class="step-tag">${st.tag}</span><div>${st.msg}</div>`;""", """        narr.innerHTML = `<span class="step-tag">${MB.noEmo(st.tag)}</span><div>${MB.noEmo(st.msg)}</div>`;""")
rep("""          cutinArea.innerHTML = `<div class="st-cutin-banner">${st.cutin}</div>`;""", """          cutinArea.innerHTML = `<div class="st-cutin-banner">${MB.noEmo(st.cutin)}</div>`;""")
rep("        diceBox.textContent = '✅ 시연 완료! [🔄 처음부터 다시보기]를 눌러 언제든 다시 감상하세요';", "        diceBox.textContent = '시연 끝. 처음부터 다시 보기를 누르면 다시 볼 수 있어요';")
rep("setTxt('✅ 시연 완료!', '[🔄 다시보기]로 언제든 다시 볼 수 있어요. 보드를 손가락으로 보면서 확인해 보세요.');", "setTxt('시연 끝', '다시 보기를 누르면 처음부터 볼 수 있어요.');")
# 3D 시연이 안 되면 옛 2D 시연 화면(이모지·옛 디자인) 대신 캐릭터 고르기 화면으로
rep("""    $('hud').classList.add('hidden'); $('select').classList.remove('gone');
    openSkillTheater2D(mode, id);
  });""", """    $('hud').classList.add('hidden'); $('select').classList.remove('gone');
    openBiWin();
  });""")
# 대본 고침 (실제 판정과 맞추기)
rep("적중률 92% · HIT 1.5배 확대", "적중률 92% · 맞히는 범위 1.32배")
rep("HIT 구간이 <b>1.5배 넓어</b>", "HIT 구간이 <b>1.32배 넓어</b>")
rep("관광지를 사거나 다시 방문할 때마다 통행료가 영구 2배로 뛰고 홀/짝 선택권이 +1회 충전되며, 출발지 월급을 1.5배(+300G)로 두둑하게 받습니다!",
    "관광지를 사면 통행료가 2배가 되고 홀/짝 선택이 1번 늘어요(최대 5번, 이미 2배면 그대로). 출발지 월급은 1.5배로 받아요.")
rep("3건물 즉시 ★랜드마크 & 통행료 x8배!", "3건물이면 85%로 ★랜드마크 & 통행료 2·4·8배!")
rep("msg: '내 도시에 건물 3개를 지으면 즉시 <b>★랜드마크</b>가 되며 <b>x2·x4·x8배 배수</b>가 자동으로 붙습니다!'",
    "msg: '내 도시에 건물 3개를 지으면 85%로 <b>★랜드마크</b>가 되고 <b>2·4·8배 중 하나</b>가 붙어요!'")
for a, b in [('잘못된 가이드북을 건네', '돌아가는 표지판을 보여 주며'), ('확성기 음파가 퍼지며', '줄모음 피리 소리가 퍼지며'), ('(자석·확성기·올림픽·블랙홀·가이드북·워터펌프)', '(자석·피리·올림픽·블랙홀·표지판·워터펌프)'), ('(공방 50% 방어 무시)', '(공격 막기 50%도 무시)'), ('(공방 50%)', '(공격 막기 50%)'), ('공방50%', '공격 막기 50%'), ('파산 공방 종결', '공격 막기 세트')]:
    n = s.count(a); s = s.replace(a, b); print(a, n)
# 등급 글자 빼고 조사 고치기
for a, b in [('<b>S 뇌온</b>는', '<b>뇌온</b>은'), ('<b>S 모루</b>가', '<b>모루</b>가'), ('<b>S+ 노바</b>가', '<b>노바</b>가'),
             ('<b>S+ 뚝딱</b>가', '<b>뚝딱</b>이'), ('<b>S+ 루핀</b>이', '<b>루핀</b>이'), ('<b>S+ 몽글</b>가', '<b>몽글</b>이'),
             ('<b>S+ 통통</b>은', '<b>통통</b>은'), ('<b>S+ 하람</b>이', '<b>하람</b>이')]:
    rep(a, b)
open(path, 'w', encoding='utf-8').write(s)
print('ok')
