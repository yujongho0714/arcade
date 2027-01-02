/* 고장 기록 (2027-01-02 종호 님 승인): 아이 폰에서 난 오류와 '갑자기 꺼짐'을 서버 cardz/errlog/날짜 에 남김. 정도 카드와 같은 곳이고 앞에 게임 이름이 붙음(arcade:error).
   이름·번호·채팅 글은 안 보냄. 긴 숫자는 # 으로 지움. 보는 법: 그 주소 끝에 .json (관리 계정) */
(function(){
  var ME = document.currentScript, G = (ME && ME.getAttribute('data-g')) || 'arcade', MAX = 8, n = 0, seen = {};
  var URLB = 'https://taekwondo-wordgame-default-rtdb.asia-southeast1.firebasedatabase.app/cardz/errlog/';
  var live = function(){ return /github\.io$/.test(location.hostname) || !!window.__elTest; };
  var cut = function(v, k){ return String(v == null ? '' : v).replace(/\d{4,}/g, '#').slice(0, k); };
  function state(){ var o = {}; try{ var d = typeof Online !== 'undefined' && Online.lastData; if(d){ o.g = d.game || 'word'; o.s = d.status; } var v = typeof OnlineUI !== 'undefined' && OnlineUI._view; if(v) o.v = v; }catch(e){} return o; }
  function log(kind, m, stack, file){
    try{ m = cut(m, 200); if(!live() || n >= MAX || !m || /^Script error/.test(m) && !stack || /ResizeObserver loop/.test(m) || seen[kind + m]) return; seen[kind + m] = 1; n++;
      var d = new Date(), day = d.getFullYear() * 1e4 + (d.getMonth() + 1) * 100 + d.getDate();
      fetch(URLB + day + '.json', { method: 'POST', headers: { 'Content-Type': 'application/json' }, keepalive: true, body: JSON.stringify({ k: G + ':' + kind, m: m, s: cut(stack, 400), f: cut(file, 60), st: state(), w: innerWidth, h: innerHeight, ua: navigator.userAgent.slice(0, 140), t: Date.now() }) }).catch(function(){}); }catch(e){} }
  window.JDLog = log;
  addEventListener('error', function(e){ if(e.message) log('error', e.message, e.error && e.error.stack, String(e.filename || '').split('/').pop() + ':' + (e.lineno || 0)); });
  addEventListener('unhandledrejection', function(e){ var r = e.reason || {}; var m = r.message || r; if(/play\(\)|AbortError|NotAllowed|NetworkError|Failed to fetch|offline/i.test(String(m) + (r.name || ''))) return; log('reject', m, r.stack); });
  addEventListener('webglcontextlost', function(){ log('gl_lost', '화면이 끊김'); }, true);
  /* 갑자기 꺼짐: 켜져 있다는 표시를 남기고, 제대로 나갈 때·화면을 내릴 때 지움. 다음에 켰는데 2시간 안의 표시가 남아 있으면 꺼진 것 */
  if(window.top === window){ var K = 'jd_alive_' + G, on = function(v){ try{ v ? localStorage.setItem(K, Date.now()) : localStorage.removeItem(K); }catch(e){} }, was = 0; try{ was = +localStorage.getItem(K) || 0; }catch(e){}
    if(was && Date.now() - was < 72e5) setTimeout(function(){ log('killed', '지난번에 갑자기 꺼짐'); }, 4000);
    on(!document.hidden); addEventListener('pagehide', function(){ on(0); }); addEventListener('pageshow', function(){ on(1); }); document.addEventListener('visibilitychange', function(){ on(!document.hidden); }); setInterval(function(){ if(!document.hidden) on(1); }, 20000); }
})();
