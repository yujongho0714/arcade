/* 포켓몬 주얼 밸런스 숫자 — 게임과 시뮬레이션이 같이 읽어요. 바꾸면 design/balance/tuning-changelog.md에 한 줄 남겨요. */
window.TUNE = {
  winPts:     { value: 15, min: 10, max: 21, unit: '점', why: '이 점수에 닿은 바퀴가 끝나면 게임 끝 (원작 기준)' },
  maxTokens:  { value: 10, min: 8,  max: 12, unit: '개', why: '들고 있을 수 있는 주얼 수' },
  maxReserve: { value: 3,  min: 1,  max: 4,  unit: '장', why: '찜할 수 있는 카드 수' },
  noblePts:   { value: 3,  min: 2,  max: 5,  unit: '점', why: '전설 포켓몬이 오면 받는 점수' },
  bank:       { value: { 2: 4, 3: 5, 4: 7 }, unit: '색마다 개', why: '인원별 주얼 더미 크기 (원작 기준)' },
  master:     { value: 5,  min: 3,  max: 7,  unit: '개', why: '마스터볼(아무 색) 수' },
  take2Min:   { value: 4,  min: 3,  max: 5,  unit: '개', why: '같은 색 2개를 가져가려면 더미에 이만큼 있어야 함' },
  // 카드 비용 틀: [점수, {s: 자기 색, o1~o4: 다음 색부터 차례로}] — 타입마다 같은 틀을 돌려 써서 다섯 타입이 똑같은 조건
  pat: { value: {
    1: [[0, { o1: 1, o2: 1, o3: 1, o4: 1 }], [0, { o1: 1, o2: 2, o3: 1, o4: 1 }], [0, { o1: 2, o2: 2, o4: 1 }], [0, { s: 1, o1: 3, o3: 1 }], [0, { o2: 2, o3: 1 }], [0, { o1: 2, o4: 2 }], [0, { o3: 3 }], [1, { o2: 4 }]],
    2: [[1, { o1: 3, o2: 2, o3: 1 }], [2, { s: 2, o1: 3, o3: 2 }], [2, { o2: 4, o3: 2, o4: 1 }], [2, { o1: 5, o2: 2 }], [2, { o3: 5 }], [3, { s: 6 }]],
    3: [[4, { o1: 3, o2: 3, o3: 4, o4: 3 }], [4, { o1: 7 }], [4, { s: 3, o1: 5, o2: 3 }], [5, { s: 3, o1: 7 }]]
  }, why: '2026-12-19: 2·3단계 점수 올리고 값 내림 (판 길이 줄이기)' },
  nobleReq:   { value: [[3, 3], [4, 2]], why: '전설 조건: [색마다 카드 수, 색 수] 중 하나를 무작위' },
  firstRandom:{ value: true, why: '2026-12-19: 먼저 하는 사람 무작위 (2인 선공 승률 61%였음)' }
};
window.TUNE.startTokens = { value: 0, min: 0, max: 3, unit: '개', why: '처음에 받는 주얼 (서로 다른 색 무작위)' };
// 규칙 단계 — 고른 단계의 숫자가 위 값을 덮어써요 (pro = 원작 그대로)
window.RULES = {
  easy: { nm: '초보', sub: '10점 · 주얼 12개까지 · 같은 색 2개 쉽게 · 전설 조건 낮게 · 주얼 2개 들고 시작', set: { winPts: 10, maxTokens: 12, take2Min: 3, nobleReq: [[2, 3], [3, 2]], startTokens: 2 } },
  mid:  { nm: '중수', sub: '13점 · 전설 조건 조금 낮게 · 주얼 1개 들고 시작', set: { winPts: 13, nobleReq: [[3, 2], [3, 3]], startTokens: 1 } },
  pro:  { nm: '원작', sub: '15점 · 원작 규칙 그대로', set: {} }
};
window.RULE_BASE = {}; Object.keys(window.TUNE).forEach(k => window.RULE_BASE[k] = JSON.stringify(window.TUNE[k].value));
window.applyRules = k => { Object.keys(window.RULE_BASE).forEach(x => window.TUNE[x].value = JSON.parse(window.RULE_BASE[x])); const r = window.RULES[k] || window.RULES.pro; Object.keys(r.set).forEach(x => window.TUNE[x].value = JSON.parse(JSON.stringify(r.set[x]))); };
window.TV = k => window.TUNE[k].value;
