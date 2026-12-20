"""모두의마블 설정 창 뒤로 가기 기록 정리 (patch_ui_a7_setup 뒤) - 2026-12-21
GPT 결과검수(4cc666e): 게임 시작 때 설정 창 기록({smc:1})이 남아 시작→나가기를 되풀이하면 기록이 쌓임
→ 설정 창을 열 때 게임이 남긴 기록 위면 바꿔 쓰고, 게임 시작 때 그 기록을 게임 기록({mb:1})으로 바꿔 쓰고(replaceState) 게임 쪽이 새로 쌓지 않게 함
사용: python3 -I patch_ui_a7b_hist.py marble/index.html
"""
import sys
path = sys.argv[1]
s = open(path, encoding='utf-8').read()
a = """    $('smcGo').onclick = () => { $('smcAiWin').classList.add('hidden'); $('startBtn').click(); };"""
b = """    $('smcGo').onclick = () => {
      $('smcAiWin').classList.add('hidden');
      if (history.state && history.state.smc) { try { history.replaceState({ mb: 1 }, ''); MB._backArmed = true; } catch (e) {} }
      $('startBtn').click();
    };"""
assert s.count(a) == 1, s.count(a)
s = s.replace(a, b)
# 설정 창을 열 때: 게임이 남긴 기록({mb:1}) 위면 새로 쌓지 않고 바꿔 씀
a2 = """if (!$('startModal').classList.contains('hidden') && !(history.state && history.state.smc)) { try { history.pushState({ smc: 1 }, ''); } catch (e) {} } })"""
b2 = """if (!$('startModal').classList.contains('hidden') && !(history.state && history.state.smc)) { try { if (history.state && history.state.mb) history.replaceState({ smc: 1 }, ''); else history.pushState({ smc: 1 }, ''); } catch (e) {} } })"""
assert s.count(a2) == 1, s.count(a2)
s = s.replace(a2, b2)
open(path, 'w', encoding='utf-8').write(s)
print('ok')
