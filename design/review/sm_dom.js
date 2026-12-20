(()=>{
const $=id=>document.getElementById(id), box=document.querySelector('#startModal .nm-start-box');
if(box.dataset.v2) return; box.dataset.v2=1;
const secs=[...box.children];
// secs: 0 h2, 1 rule, 2 map, 3 mode, 4 ai, 5 start-give, 6 deck, 7 buttons
const [h2,ruleS,mapS,modeS,aiS,giveS,deckS,btnS]=secs;
const img=(document.querySelector('#biStrip .bw-sl.on img')||{}).src||'';
const nm=($('biName')||{}).textContent||'';
const head=document.createElement('div'); head.className='sm-head';
head.innerHTML=`<img src="${img}" alt=""><div><b>${nm}</b><span>게임 설정</span></div>`;
h2.replaceWith(head);
const scroll=document.createElement('div'); scroll.className='sm-scroll';
const t=(sec,txt)=>{const l=sec.querySelector(':scope > div > div:first-child, :scope > div:first-child'); };
const lab=(sec,txt)=>{const d=sec.firstElementChild; if(d && !d.id && d.tagName==='DIV' && !d.className) d.textContent=txt;};
lab(mapS,'판 고르기'); lab(modeS,'몇 명이서 할까요?'); lab(aiS,'컴퓨터 실력'); lab(ruleS,'규칙');
mapS.querySelectorAll('.nm-map-card').forEach(c=>{const b=c.querySelector('b'); b.textContent=b.textContent.replace(/^[^가-힣A-Za-z]+/,'').replace(' 맵','');
  c.querySelector('small').textContent = c.dataset.map==='god' ? '특수 칸에 서면 길을 막거나 내 도시를 공짜로 키워요' : '물줄기를 흘려 상대를 쓸어 보내요';
  const db=c.querySelector('.nm-map-demo-btn'); db.textContent='미리보기';});
const mn={'1v1':['1대1','둘이서'],'3p':['3명','각자'],'4p':['4명','각자'],'2v2':['2대2','팀전']};
modeS.querySelectorAll('[data-mode]').forEach(c=>{c.querySelector('b').textContent=mn[c.dataset.mode][0]; c.querySelector('small').textContent=mn[c.dataset.mode][1];});
ruleS.querySelector('[data-rule=builtin] small').textContent='캐릭터마다 능력 4개';
ruleS.querySelector('[data-rule=items] small').textContent='아이템을 골라 끼워요';
scroll.append(mapS,modeS,aiS,ruleS,giveS,deckS);
box.insertBefore(scroll,btnS);
btnS.className='sm-foot';
btnS.insertBefore($('cancelStartModalBtn'),$('startBtn'));
$('startBtn').textContent='게임 시작';
const fix=()=>{ $('aiLvBar').querySelectorAll('.nm-mode-card b').forEach(b=>b.textContent=b.textContent.replace(/^[^가-힣A-Za-z]+/,'')); const d=$('aiLvDesc'); if(d){ d.innerHTML=d.innerHTML.replace(/<b[^>]*>[^<]*<\/b>\s*—\s*/,''); if(document.querySelector('[data-rule=builtin].sel')) d.textContent=d.textContent.split('.')[0]+'.'; }
  $('ruleDesc').textContent= document.querySelector('[data-rule=builtin].sel') ? '모두 가진 기본 능력: 주사위 조절 자주 (90%) · 무인도 탈출 자주 (80%) · 공격 막기 반반 (50%) · 천사카드 무력화 자주 (70%)' : '';
  box.classList.toggle('rule-items', !document.querySelector('[data-rule=builtin].sel'));};
fix(); new MutationObserver(fix).observe($('aiLvBar'),{childList:true});
})();
