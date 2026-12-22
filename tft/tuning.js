/* 포켓몬 오토배틀 밸런스 숫자 — 게임과 시뮬레이션이 같이 읽어요. 바꾸면 design/balance/tuning-changelog.md에 한 줄 남겨요. */
window.TUNE = {
  startHp:    { value: 100, min: 50, max: 150, unit: '체력', why: '플레이어 시작 체력' },
  income:     { value: 5, min: 3, max: 8, unit: '골드/라운드', why: '기본 수입 (첫 라운드는 -1)' },
  interestCap:{ value: 5, min: 0, max: 8, unit: '골드', why: '10골드마다 1, 최대' },
  streak:     { value: [[3, 2], [2, 1]], unit: '[연승 수, 골드]', why: '연승 보너스' },
  roundXp:    { value: 2, min: 0, max: 4, unit: '경험치', why: '라운드마다 공짜 경험치' },
  xpCost:     { value: 4, min: 2, max: 6, unit: '골드', why: '경험치 4 사는 값' },
  rollCost:   { value: 2, min: 1, max: 4, unit: '골드', why: '상점 새로고침 값' },
  xpNeed:     { value: [0, 2, 2, 6, 10, 20, 36, 56, 80], unit: '경험치', why: '레벨마다 필요한 경험치 (TFT 기준)' },
  odds:       { value: { 1: [100, 0, 0, 0, 0], 2: [100, 0, 0, 0, 0], 3: [75, 25, 0, 0, 0], 4: [55, 30, 15, 0, 0], 5: [45, 33, 20, 2, 0], 6: [30, 40, 25, 5, 0], 7: [19, 30, 35, 15, 1], 8: [16, 20, 35, 25, 4], 9: [9, 15, 30, 30, 16] }, unit: '%', why: '레벨별 상점 등장 확률 (1~5골드 포켓몬)' },
  poolSize:   { value: [0, 22, 18, 13, 10, 8], unit: '마리', why: '값마다 공용 더미에 있는 수' },
  starMult:   { value: [0, 1, 1.8, 3.2], unit: '배', why: '별 1·2·3 능력치 배수' },
  lossDmg:    { value: [3, 2.5, 2], unit: '[기본, 라운드 나눔, 남은 별마다]', why: '2026-12-19: 진 쪽 피해 = 3 + 라운드/2.5 + 남은 별×2 (25→17라운드)' },
  hpForm:     { value: [420, 160], unit: '[기본, 값마다]', why: '체력 = (기본+값×160)×√((HP+방어)/140)' },
  atkForm:    { value: [38, 14], unit: '[기본, 값마다]', why: '공격 = (기본+값×14)×√(공격/85)' },
  skillMult:  { value: 2.6, min: 1.5, max: 4, unit: '배', why: '기술 = 공격×2.6×에스퍼 보너스' },
  manaPerHit: { value: 12, min: 6, max: 20, unit: '마나', why: '때릴 때 차는 마나 (100이면 기술)' },
  ownBonus:   { value: 0.1, min: 0, max: 0.3, unit: '배', why: '2026-12-23: 정도 카드에서 열었을 때 내가 가진 카드 포켓몬은 내 판에서 체력·공격 +10%' },
  fightTime:  { value: 30, min: 20, max: 60, unit: '초', why: '전투 시간 제한' },
  trait: { value: {
    f: [.15, .32, .55], w: [.22, .48, .8], g: [.04, .07, .11], e: [.15, .35, .6], p: [.6, 1.2, 2]
  }, th: [2, 4, 6], why: '2026-12-19: 타입 2/4/6마리 효과 — 불꽃만 1등 36%라 다시 맞춤 · 2026-12-20: 물 .25/.55/.9 → .22/.48/.8 (물만 모으기 1등 33%)' }
};
window.TV = k => window.TUNE[k].value;
