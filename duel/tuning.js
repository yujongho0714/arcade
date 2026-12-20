/* 포켓몬 듀엘 밸런스 숫자 — 게임과 시뮬레이션이 같이 읽어요. 바꾸면 design/balance/tuning-changelog.md에 한 줄 남겨요. */
window.TUNE = {
  genHp:      { value: 36, min: 20, max: 50, unit: '체력', why: '2026-12-19: 25→36 (6턴 만에 끝나던 걸 늘림)' },
  genAtk:     { value: 2,  min: 1,  max: 4,  unit: '공격', why: '대장 공격력' },
  secondMana: { value: 2,  min: 0,  max: 3,  unit: '마나', why: '2026-12-19: 나중에 하는 쪽 첫 차례 추가 마나 (선공 87%였음)' },
  startHand:  { value: 4,  min: 3,  max: 6,  unit: '장', why: '처음 손패 (나중 쪽은 +1장)' },
  handMax:    { value: 6,  min: 5,  max: 8,  unit: '장', why: '손패 최대' },
  maxMana:    { value: 9,  min: 6,  max: 10, unit: '마나', why: '마나 최대 (Duelyst 기준)' },
  move:       { value: 2,  min: 1,  max: 3,  unit: '칸', why: '한 번에 움직이는 칸' },
  psyRange:   { value: 3,  min: 2,  max: 9,  unit: '칸', why: '2026-12-19: 에스퍼 공격 거리 (판 전체→3)' },
  waterHeal:  { value: 4,  min: 0,  max: 8,  unit: '체력', why: '2026-12-19: 3→4 물이 나올 때 대장 회복' },
  grassHeal:  { value: 2,  min: 0,  max: 4,  unit: '체력', why: '2026-12-19: 1→2 풀 매 턴 회복' },
  zapDmg:     { value: 2,  min: 0,  max: 4,  unit: '피해', why: '전기가 나올 때 번개' },
  legendAoe:  { value: 2,  min: 0,  max: 4,  unit: '피해', why: '전설이 나올 때 상대 포켓몬 전부' },
  legendBudget:{ value: 15, min: 12, max: 22, unit: '공+체', why: '2026-12-20: 17→15 (낸 쪽 승률 74%, 늦게 나오는 카드라 일부는 살아남은 쪽 효과)' },
  budget:     { value: [2, 1], unit: '[마나당, 기본]', why: '포켓몬 공+체 합 = 마나×2+1' },
  costBands:  { value: { 1: [300, 400], 2: [420, 480], 3: [520, 540] }, unit: '종족값 합', why: '단계 안에서 종족값으로 마나 1~3칸 나눔' },
  typeBudget: { value: { f: -.1, w: .08, g: .12, e: .06, p: -.12 }, unit: '비율', why: '2026-12-20: 한 타입 덱끼리 불꽃 75%·풀 26%라 맞춤 → 45~54%' },
  firstMana:  { value: -1, min: -1, max: 0, unit: '마나', why: '2026-12-20: 먼저 하는 쪽 첫 차례 마나 -1 (선공 61% → 52%)' },
  deck:       { value: [11, 8, 5, 1], unit: '장', why: '덱 구성: 기본·1진화·2진화·전설' }
};
window.TV = k => window.TUNE[k].value;
