# AGENTS.md — 끝말 오락실 (arcade)

Claude, GPT(코덱스) 등 이 저장소에서 일하는 AI가 먼저 읽는 파일. 지금 상태와 남은 일은 `STATUS.md`에 있다. 둘 다 읽고 시작한다.

## 이 저장소
- 태권도장 아이들(초등학생)이 폰으로 하는 웹 게임 모음. 주소: https://yujongho0714.github.io/arcade/
- `main`에 올리면 바로 배포된다. 올릴 때마다 `sw.js`의 `VERSION`을 하나 올린다(안 올리면 폰이 옛 파일을 계속 씀).
- 빌드 도구 없음. 게임마다 HTML 파일 하나(또는 폴더 하나). 큰 파일(`index.html` 약 7MB, `marble/index.html` 약 2.8MB)은 그림이 base64로 들어 있으니 고칠 곳만 좁게 찾아 고친다.
- 데이터: Firebase 프로젝트 `taekwondo-wordgame`. 실제 아이들 기록에 시험 값을 쓰지 않는다.

## 일하는 방식
1. 고치기 전에 실제 파일을 열어 확인한다. 인수인계 문서·메모는 그때 상태일 뿐이다.
2. 요청받은 것만 고친다. 이미 있는 기능을 묻지 않고 지우거나 옮기지 않는다. 고치다 기존 기능이 사라지면 완료가 아니다.
3. 단순하게. 필요 없는 구조·라이브러리를 더하지 않는다.
4. 끝났다고 말하기 전에 실제로 돌려 본다(브라우저로 열기, 폰 세로·가로 크기, 콘솔 오류). 못 해 본 것은 "확인 못 함"이라고 쓴다.
5. 게임 숫자(확률·돈·데미지)는 파일 위쪽 한곳에 모은다. 밸런스는 시뮬레이터로 여러 판 돌려 확인한다(예: `tools/marble/sim.py`, `tools/balance/`).
6. 큰 화면 개편은 바로 바꾸지 않고 시안 2~3개를 먼저 보여 준다.
7. 다른 AI의 의견은 검토 자료다. 직접 돌려 본 결과가 근거다.

## 꼭 지킬 규칙
- 차례가 있는 게임은 시작할 때 '선 정하기 카드 뽑기'로 순서를 정한다(공용 `assets/turnpick/turnpick.js`, 2026-12-20 종호 님).
- 화면 문구·디자인에 이모지와 AI 티 나는 말투를 새로 넣지 않는다. 아이콘은 SVG나 받은 그림으로.
- 게임 그림·효과는 코드로 대충 그리지 않는다. 제미나이로 고퀄 그림을 뽑아 쓴다(영어 프롬프트).
- 도트 아바타는 머리카락을 지우거나 자르지 않는다.
- 모든 게임 최대 4명. 무엇을 해도 경험치·골드가 오른다.
- 폰에서 누르는 곳은 손가락 크기(48px 이상), 키보드가 올라와도 화면이 다 보여야 한다.
- 사용자(관장님)에게 하는 설명은 한글로, 초등학생에게 말하듯 쉽게.

## 모두의마블 (`marble/`)
- 원본 기준: 커밋 bd33855의 `marble/index.html`. 지금 파일은 여기에 `tools/marble/patch_engine.py → patch_chars.py → patch_kit4.py → patch_ui.py → patch_charwin.py → patch_review1.py → patch_art_a.py → patch_ui_a2.py → patch_ui_a3.py → patch_ui_a4.py → patch_ui_a5.py → patch_ui_a6_block.py → patch_ui_a7_setup.py → patch_ui_a7b_hist.py → patch_ui_a8_reskin.py → patch_ui_a8b_items.py → patch_ui_a9_eqwin.py → patch_ui_a9b_text.py → patch_ui_a9c_theater.py → patch_ui_b0_open.py → patch_ui_b1_board.py → patch_ui_b1b_style.py → patch_ui_b1c_lmtag.py → patch_ui_b2_emoji.py → patch_ui_b2b_emoji_fix.py → patch_ui_b3_tile.py → patch_ui_b4_parity.py → patch_ui_b5_landscape.py → patch_ui_b5b_fold.py → patch_ui_b5c_rotate.py → patch_ui_b6_layoutedit.py` 순서로 패치한 것. 새 그림은 `marble/bi/`, 판 그림 A(하늘 장난감)는 `marble/art/a/`, 화면 틀(카드·정보 띠·카드 버튼)은 `marble/art/ui/`(Kenney UI Pack CC0 + 라이선스 파일) (파일 이름에 a01 같은 버전을 붙이고, 바꾸면 이름을 바꾼다: 서비스워커가 ?v= 를 무시함).
- '캐릭터 능력' 규칙: 아이템 없음, 캐릭터 8명마다 능력 4칸(공격·인수·건설·이동/특기). 공통 숫자는 `BUILTIN`, 캐릭터 숫자는 `BI_LIST`의 `kit`.
- 시뮬: `python3 tools/marble/sim.py <html 절대경로> <판수> <1v1|3p|4p> <시드>` → `python3 tools/marble/analyze.py 결과.json`
