// 곡 분석과 자동 채보. 브라우저 작업자(worker)와 Node 시험이 같이 쓴다.
(function(G){
'use strict';
// ===== 조절 숫자는 여기 한곳에 =====
const LV=['EASY','NORMAL','HARD'],LVI=[1,2,3]; // 화면에는 셋만, 안쪽 규칙은 0~4단계
const KEYRULE={nps:[1.2,2.1,3.3,5,7.2],peak:[2,4,6,9,13],jack:[.35,.25,.18,.13,.1],chord:[0,.05,.12,.2,.28],hold:[.6,.8,.85,.85,.8]};
const PUMPRULE={nps:[1,1.6,2.7,4,5.6],peak:[2,3,5,7,10],jack:[.5,.35,.25,.18,.14],chord:[0,.03,.08,.14,.18],hold:[.5,.7,.78,.7,.6]};
const KEYCAP={1:3,2:5,3:7,4:10,5:13};
const JUDGE=[[85,130,170,210],[80,125,165,200],[62,102,142,178],[48,82,118,150],[42,74,106,136]]; // 2026-12-26 종호 님: 살짝 유하게
function fft(re,im){const n=re.length;for(let i=1,j=0;i<n;i++){let b=n>>1;for(;j&b;b>>=1)j^=b;j^=b;if(i<j){let t=re[i];re[i]=re[j];re[j]=t;t=im[i];im[i]=im[j];im[j]=t}}
 for(let l=2;l<=n;l<<=1){const w=-2*Math.PI/l,h=l>>1;for(let k=0;k<h;k++){const c=Math.cos(w*k),s=Math.sin(w*k);for(let i=k;i<n;i+=l){const a=i+h,x=re[a]*c-im[a]*s,y=re[a]*s+im[a]*c;re[a]=re[i]-x;im[a]=im[i]-y;re[i]+=x;im[i]+=y}}}}
const med=a=>{const b=[...a].sort((x,y)=>x-y);return b.length?b[b.length>>1]:0};
// 22050Hz 모노 -> 대역별 소리 시작 세기(10ms 간격) + 음이름 분포
function spec(x,sr){const N=1024,hop=Math.round(sr/100),n=Math.max(0,Math.floor((x.length-N)/hop)),re=new Float32Array(N),im=new Float32Array(N),win=new Float32Array(N);for(let i=0;i<N;i++)win[i]=.5-.5*Math.cos(2*Math.PI*i/N);
 const B=[[2,7],[7,24],[24,100],[100,430]],fl=B.map(()=>new Float32Array(n)),en=new Float32Array(n),cen=new Float32Array(n),ch=new Float64Array(12);let pv=new Float32Array(N/2),cu=new Float32Array(N/2);const pc=new Int8Array(N/2).fill(-1);for(let i=6;i<100;i++)pc[i]=((Math.round(69+12*Math.log2(i*sr/N/440))%12)+12)%12;
 for(let f=0;f<n;f++){let e=0,cs=0;for(let i=0;i<N;i++){re[i]=x[f*hop+i]*win[i];im[i]=0}fft(re,im);for(let i=1;i<N/2;i++){const p=re[i]*re[i]+im[i]*im[i];e+=p;cu[i]=Math.log1p(60*Math.sqrt(p));if(i>5&&i<100){ch[pc[i]]+=Math.sqrt(p);}cs+=i*cu[i]}
  for(let b=0;b<4;b++){let s=0;for(let i=B[b][0];i<B[b][1];i++){const d=cu[i]-Math.max(pv[i],i>1?pv[i-1]:0,pv[i+1]||0);if(d>0)s+=d}fl[b][f]=s/Math.sqrt(B[b][1]-B[b][0])}
  en[f]=Math.sqrt(e/N);cen[f]=cs;const t=pv;pv=cu;cu=t}
 const off=N/2/sr; // 창 가운데 시각
 for(const a of fl){let m=0;const s=[...a].sort((p,q)=>p-q);m=s[Math.floor(s.length*.98)]||1;for(let i=0;i<a.length;i++)a[i]=Math.min(2,a[i]/m)}
 return{fl,en,ch,n,off,dt:hop/sr}}
function beats(S){const n=S.n,o=new Float32Array(n);for(let i=0;i<n;i++)o[i]=S.fl[0][i]*1.1+S.fl[1][i]*.6+S.fl[2][i]*.7+S.fl[3][i]*.6;
 const lm=new Float32Array(n);let s=0;const W=40;for(let i=0;i<n+W;i++){if(i<n)s+=o[i];if(i-2*W>=0)s-=o[i-2*W];if(i-W>=0)lm[i-W]=s/(2*W)}for(let i=0;i<n;i++)o[i]=Math.max(0,o[i]-lm[i]);
 const ac=l=>{let v=0;for(let i=l;i<n;i++)v+=o[i]*o[i-l];return v/(n-l)};const A=new Float32Array(420);for(let l=20;l<420;l++)A[l]=ac(l);
 let best=0,bl=50;for(let l=30;l<=100;l++){const at=q=>{const i=Math.floor(q),f=q-i;return i+1<420?A[i]*(1-f)+A[i+1]*f:0};let mx=0;for(let d=-.5;d<=.5;d+=.1){const q=l+d;const v=at(q)+.5*at(2*q)+.25*at(3*q)+.35*at(4*q);if(v>mx){mx=v;var bq=q}}const bpm=6000/l,w=Math.exp(-.5*Math.pow(Math.log2(bpm/118)/.75,2));if(mx*w>best){best=mx*w;bl=bq}}
 // 자리 맞추기(동적계획법)
 const run=(P)=>{const C=new Float32Array(n),b=new Int32Array(n).fill(-1);for(let i=0;i<n;i++){let m=0,k=-1;for(let j=Math.max(0,Math.round(i-2*P));j<=i-P/2;j++){const d=Math.log((i-j)/P),v=C[j]-60*o0*d*d;if(v>m){m=v;k=j}}C[i]=o[i]+m*.998;b[i]=k}let e=n-1,m=-1;for(let i=Math.max(0,n-Math.round(P*2));i<n;i++)if(C[i]>m){m=C[i];e=i}const r=[];while(e>=0){r.push(e);e=b[e]}return r.reverse()};
 let o0=0;for(let i=0;i<n;i++)o0+=o[i]*o[i];o0=Math.sqrt(o0/n);let r=run(bl);const ref=i=>{if(i<1||i>=n-1)return i;const a=o[i-1],b=o[i],c=o[i+1],d=a-2*b+c;return d<0?i+Math.max(-.5,Math.min(.5,.5*(a-c)/d)):i};
 let bt=r.map(i=>ref(i)*S.dt+S.off);
 // 일정한 빠르기의 곡이면 곧은 격자로 다림질
 const fit=()=>{let per=bl*S.dt,ph=0,bs=-1;const sc=(p,h)=>{let v=0,c=0;for(let t=h;t<n*S.dt;t+=p){const i=Math.round((t-S.off)/S.dt);if(i>0&&i<n-1){v+=Math.max(o[i],o[i-1]*.7,o[i+1]*.7);c++}}return v/Math.max(1,c)};
  for(let w=.012,st=per*.0012,pass=0;pass<3;pass++){const c=per,h0=ph;for(let p=c*(1-w);p<=c*(1+w);p+=st){const hs=pass?Math.min(.05,.05/(pass*2)):p/2,hc=pass?h0:p/2,hd=pass?.004:.01;for(let h=hc-hs;h<hc+hs;h+=hd){const v=sc(p,((h%p)+p)%p);if(v>bs){bs=v;per=p;ph=((h%p)+p)%p}}}w/=8;st/=8}return{per,ph,bs}};
 let g=fit();let raw=0;for(const i of r)raw+=o[i];raw/=Math.max(1,r.length);let near=0;for(const t of bt){const d=((t-g.ph)/g.per);if(Math.abs(d-Math.round(d))*g.per<.045)near++}let steady=near/Math.max(1,bt.length)>.72;
 // 세박자로 잘못 센 곡: 빠르기를 2/3, 3/2로 바꿔 다시 맞춰 보고 곧게 맞는 쪽을 쓴다
 if(!steady){const b0=bl;let top=.72,hit=null;for(const k of[2/3,1.5,.75,4/3]){bl=b0*k;if(bl<30||bl>110)continue;const R=run(bl),q=fit(),t2=R.map(i=>ref(i)*S.dt+S.off);let m=0;for(const t of t2){const d=(t-q.ph)/q.per;if(Math.abs(d-Math.round(d))*q.per<.045)m++}m/=Math.max(1,t2.length);if(m>top){top=m;hit=[bl,q]}}if(hit){bl=hit[0];g=hit[1];steady=true}else bl=b0}
 if(steady){bt=[];for(let t=g.ph;t<n*S.dt;t+=g.per)bt.push(t)}else if(bt.length>1){while(bt[0]>bl*S.dt*.7)bt.unshift(bt[0]-(bt[1]-bt[0]));while(bt[bt.length-1]<n*S.dt-bl*S.dt)bt.push(2*bt[bt.length-1]-bt[bt.length-2])}
 // 첫 박 찾기: 쿵이 센 자리 + 화음 바뀌는 자리
 let d0=0,dm=-1;for(let k=0;k<4;k++){let v=0,c=0;for(let i=k;i<bt.length;i+=4){const j=Math.round((bt[i]-S.off)/S.dt);for(let q=-2;q<=2;q++)if(j+q>=0&&j+q<n)v+=S.fl[0][j+q]+.6*S.fl[1][j+q]-.5*S.fl[3][j+q];c++}v/=Math.max(1,c);if(v>dm+.02){dm=v;d0=k}}
 const bpm=steady?60/g.per:60/med(bt.slice(1).map((t,i)=>t-bt[i]));return{beats:bt,bpm,steady,down:d0,o}}
// 목소리 음정 (16kHz 정도 모노 -> 10ms마다 미디 음)
function melody(x,sr){let d=Math.max(1,Math.round(sr/11025));const s2=sr/d,m=Math.floor(x.length/d),y=new Float32Array(m);for(let i=0;i<m;i++){let s=0;for(let j=0;j<d;j++)s+=x[i*d+j];y[i]=s/d}
 const W=Math.round(s2*.036),mn=Math.floor(s2/900),mx=Math.ceil(s2/75),hop=s2/100,n=Math.floor((m-W-mx)/hop),out=new Float32Array(Math.max(0,n)),en=new Float32Array(Math.max(0,n)),D=new Float32Array(mx+2);let me=0;for(let f=0;f<n;f++){const a=Math.floor(f*hop);let e=0;for(let i=0;i<W;i++)e+=y[a+i]*y[a+i];en[f]=Math.sqrt(e/W);if(en[f]>me)me=en[f]}
 const th=Math.max(.004,me*.06);for(let f=0;f<n;f++){if(en[f]<th)continue;const a=Math.floor(f*hop);let run=0,b=0,bv=9;for(let t=1;t<=mx;t++){let s=0;for(let i=0;i<W;i+=1){const q=y[a+i]-y[a+i+t];s+=q*q}run+=s;D[t]=run>0?s*t/run:1}for(let t=mn;t<mx;t++)if(D[t]<.16){while(t+1<mx&&D[t+1]<D[t])t++;b=t;bv=D[t];break}if(!b){for(let t=mn;t<mx;t++)if(D[t]<bv){bv=D[t];b=t}if(bv>.35)continue}const p=D[b-1],q=D[b],r=D[b+1],k=p-2*q+r;out[f]=69+12*Math.log2(s2/(b+(k>0?.5*(p-r)/k:0))/440)}
 const o2=new Float32Array(out.length+2);for(let f=0;f<n;f++){if(!out[f])continue;const w=[];for(let j=-4;j<=4;j++)if(out[f+j])w.push(out[f+j]);const c=med(w);if(w.length<4)continue;let v=out[f];if(Math.abs(v-c)>5)v=c;o2[f+2]=v}return{mel:o2,en}}
function notes(mel,en){const N=[];let i=0;const n=mel.length;while(i<n){if(!mel[i]){i++;continue}let j=i,w=[mel[i]],gap=0;while(j+1<n){const v=mel[j+1];if(!v){if(++gap>5)break;j++;continue}const c=med(w.slice(-24));if(Math.abs(v-c)>.8){let k=0,s=0;for(let q=1;q<=7;q++)if(mel[j+q]&&Math.abs(mel[j+q]-c)>.7&&Math.sign(mel[j+q]-c)===Math.sign(v-c))k++;if(k>=6)break}
   if(en&&j-i>9&&j+6<en.length&&en[j]<en[j-5]*.55&&en[Math.min(n-1,j+5)]>en[j]*1.7)break;gap=0;j++;w.push(v)}const e=j-gap+1;if(e-i>=8){const v=med(w);N.push([+(i/100).toFixed(2),+(e/100).toFixed(2),Math.round(v*10)/10])}i=Math.max(j+1,i+1)}return N}
const MAJ=[6.35,2.23,3.48,2.33,4.38,4.09,2.52,5.19,2.39,3.66,2.29,2.88],MIN=[6.33,2.68,3.52,5.38,2.6,3.53,2.54,4.75,3.98,2.69,3.34,3.17];
function key(ch,nt){const h=new Float64Array(12);let s=0;for(let i=0;i<12;i++)s+=ch[i];for(let i=0;i<12;i++)h[i]=ch[i]/(s||1);let t=0;for(const a of nt)t+=a[1]-a[0];if(t>5)for(const a of nt)h[((Math.round(a[2])%12)+12)%12]+=.7*(a[1]-a[0])/t;const cor=(p,k)=>{let mx=0,my=0;for(let i=0;i<12;i++){mx+=p[i]/12;my+=h[i]/12}let a=0,b=0,c=0;for(let i=0;i<12;i++){const u=p[i]-mx,v=h[(i+k)%12]-my;a+=u*v;b+=u*u;c+=v*v}return a/Math.sqrt(b*c+1e-12)};let b=-9,r=[0,0];for(let k=0;k<12;k++){const M=cor(MAJ,k),m=cor(MIN,k);if(M>b){b=M;r=[k,0]}if(m>b){b=m;r=[k,1]}}return r}
// ===== 가사 =====
const isH=c=>c>='가'&&c<='힣';const jm=c=>{const k=c.charCodeAt(0)-0xac00;return[Math.floor(k/588),Math.floor(k/28)%21,k%28]};
function sim(a,b){if(a===b)return 1;if(isH(a)&&isH(b)){const x=jm(a),y=jm(b);return(x[0]===y[0]?.4:0)+(x[1]===y[1]?.4:0)+(x[2]===y[2]?.2:0)}return a.toLowerCase()===b.toLowerCase()?1:0}
const letter=c=>/[\p{L}\p{N}]/u.test(c);
function parseAsr(t){const seg=[];let cur=null;for(const l of (t||'').split('\n')){const k=l.indexOf('\t');if(k<0)continue;const ms=+l.slice(0,k)/1000,s=l.slice(k+1);if(s==='#'){cur={a:ms,b:ms,ch:[]};seg.push(cur);continue}if(!cur)continue;if(s==='$'){cur.b=ms;continue}if(/^<\|/.test(s))continue;cur.ch.push([s,ms])}
 const out=[];for(const g of seg){const c=[];for(let i=0;i<g.ch.length;i++){const[s,t0]=g.ch[i];const nx=i+1<g.ch.length?g.ch[i+1][1]:Math.min(g.b,t0+.6);const L=[...s.replace(/\u2581/g,' ')];const m=L.filter(letter).length||1;let k=0;for(const q of L){if(letter(q)){c.push([q,t0+(nx-t0)*k/m,t0+(nx-t0)*(k+1)/m]);k++}else if(c.length&&c[c.length-1][0]!==' ')c.push([' ',t0,t0])}}if(c.some(q=>letter(q[0])))out.push(c)}return out}
const JUNK=/^(응|음|어|아|그|머|오|에|네|yeah|oh)$/i;
function breakLines(segs,max=15){const out=[];for(const c of segs){let cur=[],cnt=0;const flush=()=>{while(cur.length&&cur[0][0]===' ')cur.shift();while(cur.length&&cur[cur.length-1][0]===' ')cur.pop();if(cur.length)out.push(cur);cur=[];cnt=0};for(let i=0;i<c.length;i++){const q=c[i];if(q[0]===' '&&cur.length){const nx=c.slice(i+1).find(z=>z[0]!==' '),pv=cur[cur.length-1];const gap=nx?nx[1]-pv[1]:0;let wl=0;for(let j=i+1;j<c.length&&c[j][0]!==' ';j++)wl++;if((gap>.9&&cnt>=5)||cnt+wl>max||(cnt>=9&&gap>.5)){flush();continue}}cur.push(q);if(q[0]!==' ')cnt++}flush()}return out.filter(l=>!(l.filter(q=>q[0]!==' ').length===1&&JUNK.test(l[0][0])))}
function voiced(mel,en){const v=[];let a=-1,g=0;for(let i=0;i<mel.length;i++){if(mel[i]){if(a<0)a=i;g=0}else if(a>=0&&++g>35){if(i-g-a>15)v.push([a/100,(i-g)/100]);a=-1}}if(a>=0)v.push([a/100,mel.length/100]);return v}
// 붙여넣은 가사를 받아쓴 글자 시각에 맞춘다
function alignLyrics(text,segs,mel){const lines=text.replace(/\r/g,'').split('\n').map(s=>s.replace(/^\s*[\[(].*?[\])]\s*$/,'').trim()).filter(Boolean);const A=[];lines.forEach((l,li)=>{for(const c of l)A.push({c,li,k:letter(c)})});const U=A.filter(a=>a.k),H=[].concat(...segs).filter(q=>letter(q[0]));const n=U.length,m=H.length;if(!n)return null;let hit=0;
 if(m){const W=m+1,S=new Float32Array((n+1)*W),D=new Uint8Array((n+1)*W);for(let i=1;i<=n;i++){S[i*W]=-.28*i;D[i*W]=1}for(let j=1;j<=m;j++){S[j]=-.28*j;D[j]=2}for(let i=1;i<=n;i++)for(let j=1;j<=m;j++){const a=S[(i-1)*W+j-1]+sim(U[i-1].c,H[j-1][0])*1.5-.5,b=S[(i-1)*W+j]-.28,c=S[i*W+j-1]-.28;if(a>=b&&a>=c){S[i*W+j]=a;D[i*W+j]=0}else if(b>=c){S[i*W+j]=b;D[i*W+j]=1}else{S[i*W+j]=c;D[i*W+j]=2}}let i=n,j=m;while(i>0||j>0){const d=i&&j?D[i*W+j]:i?1:2;if(d===0){if(sim(U[i-1].c,H[j-1][0])>=.6){U[i-1].t=H[j-1][1];hit++}i--;j--}else if(d===1)i--;else j--}}
 // 외톨이 닻(앞뒤와 시간이 안 맞는 것) 버리기
 const an=()=>U.map((u,i)=>[i,u.t]).filter(a=>a[1]!=null);for(let p=0;p<2;p++){const a=an();for(let k=1;k+1<a.length;k++){const[i0,t0]=a[k-1],[i1,t1]=a[k],[i2,t2]=a[k+1];const r=(t1-t0)/(i1-i0),q=(t2-t1)/(i2-i1);if((r>4&&i1-i0<6&&q<.1)||(q>4&&i2-i1<6&&r<.05))U[i1].t=null}}
 const ratio=hit/n,vs=voiced(mel);const tot=vs.reduce((s,v)=>s+v[1]-v[0],0);const v2t=(p,q=0)=>{for(const v of vs){const d=v[1]-v[0];if(p<=d)return v[0]+p;p-=d}return vs.length?vs[vs.length-1][1]:mel.length/100};const t2v=t=>{let s=0;for(const v of vs){if(t<=v[0])return s;if(t<v[1])return s+t-v[0];s+=v[1]-v[0]}return s};
 const a=[[-1,0]].concat(an().map(([i,t])=>[i,t2v(t),t]),[[n,tot]]);for(let k=0;k+1<a.length;k++){const[i0,p0]=a[k],[i1,p1]=a[k+1],g=i1-i0;const T0=a[k][2]!=null?a[k][2]:-1e9,T1=a[k+1][2]!=null?a[k+1][2]:1e9;for(let i=i0+1;i<i1;i++){const f=i0<0?(i)/Math.max(1,i1):(i-i0)/g;let t=v2t(p0+(p1-p0)*f);
   // 닻 하나가 가까우면 그 옆에 말하는 빠르기로 붙인다(간주를 건너뛰어 엉뚱한 곳에 붙는 것 방지)
   if(T0>0&&T1<1e8&&T1-T0>g*.7+1.2){const near=T0+(i-i0)*.3,far=T1-(i1-i)*.3,ln=U[i].li;const cut=U.findIndex((u,q)=>q>i0&&q<=i1&&u.li!==U[i0].li);t=(ln===U[i0].li||(cut<0))?Math.min(near,T1-.04*(i1-i)):(ln===(U[i1]||{}).li?Math.max(far,T0+.04*(i-i0)):t)}
   else if(i0<0&&T1<1e8)t=Math.max(t,T1-(i1-i)*.45);else if(T1>1e8&&T0>0)t=Math.min(t,T0+(i-i0)*.45);
   U[i].t=Math.min(Math.max(t,T0+.04*(i-i0)),T1-.04*(i1-i))}}
 for(let i=1;i<n;i++)if(U[i].li===U[i-1].li&&U[i].t-U[i-1].t>3.6){let r=0;for(let q=i;q<n&&U[q].li===U[i].li;q++)r++;let p=0;for(let q=i-1;q>=0&&U[q].li===U[i].li;q--)p++;if(r<=2)for(let q=i;q<i+r;q++)U[q].t=U[q-1].t+.45;else if(p<=2)for(let q=i-1;q>=i-p;q--)U[q].t=U[q+1].t-.4}
 for(let i=1;i<n;i++)if(U[i].t<U[i-1].t+.04)U[i].t=U[i-1].t+.04;for(let i=0;i<n;i++){const nx=i+1<n?U[i+1].t:U[i].t+.6;U[i].e=Math.min(nx,U[i].t+1.6)}
 const out=lines.map(()=>[]);let lt=0;for(const c of A){if(c.k){out[c.li].push([c.c,+c.t.toFixed(3),+c.e.toFixed(3)]);lt=c.e}else out[c.li].push([c.c,+lt.toFixed(3),+lt.toFixed(3)])}return{lines:out.filter(l=>l.some(q=>letter(q[0]))),ratio}}
function parseLrc(t){const L=[];for(const l of t.replace(/\r/g,'').split('\n')){const m=[...l.matchAll(/\[(\d+):(\d+(?:\.\d+)?)\]/g)];if(!m.length)continue;const s=l.replace(/\[[^\]]*\]/g,'').trim();for(const q of m)L.push([+q[1]*60+ +q[2],s])}if(L.length<3)return null;L.sort((a,b)=>a[0]-b[0]);const out=[];L.forEach(([a,s],i)=>{if(!s)return;const b=Math.min(i+1<L.length?L[i+1][0]:a+5,a+Math.max(2,[...s].length*.45)),c=[...s.replace(/<[^>]*>/g,'')],n=c.filter(letter).length;let k=0;out.push(c.map(q=>letter(q)?[q,a+(b-a)*k/n,a+(b-a)*++k/n]:[q,a+(b-a)*k/n,a+(b-a)*k/n]))});return out}
// ===== 전체 분석 =====
function analyze(inst,voc,sr,asr,lyr){const mix=new Float32Array(inst.length);for(let i=0;i<mix.length;i++)mix[i]=inst[i];const S=spec(mix,sr),B=beats(S),M=melody(voc,sr),N=notes(M.mel,M.en),K=key(S.ch,N);const segs=parseAsr(asr);let lines=null,ratio=1,how='none';if(lyr&&lyr.trim()){lines=parseLrc(lyr);if(lines)how='lrc';else{const a=alignLyrics(lyr,segs,M.mel);if(a){lines=a.lines;ratio=a.ratio;how=ratio>.25?'align':'spread'}}}if(!lines){lines=breakLines(segs);how=lines.length?'asr':'none'}
 const q=a=>Array.from(a,v=>Math.round(v*50));
 return{bpm:+B.bpm.toFixed(3),steady:B.steady,beats:B.beats.map(t=>+t.toFixed(3)),down:B.down,key:K,notes:N,lines,how,ratio:+ratio.toFixed(2),fl:S.fl.map(q),off:S.off,dt:S.dt,en:Array.from(S.en,v=>Math.round(v*200)),mel:Array.from(M.mel,v=>Math.round(v*10)/10)}}
// ===== 자동 채보 =====
function rng(s){return()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
function chart(A,mode,keys,lv,seed=0){lv=LVI[lv];const R=mode==='pump'?PUMPRULE:KEYRULE,rnd=rng(keys*97+lv*13+(mode==='pump'?5:0)+Math.round(A.bpm*10)+seed*7919),SY=[...Array(9999)].map(()=>rnd());if(mode==='pump')keys=5;let bt=A.beats;if(!bt||bt.length<8)return[];
 // 느린 곡/빠른 곡은 기준 박을 접거나 편다
 const at=(b,t,w=3)=>{const i=Math.round((t-A.off)/A.dt),a=A.fl[b];let m=0;for(let j=-w;j<=w;j++)if(a[i+j]>m)m=a[i+j];return m/50};
 const vs=new Map();const nts=[];for(const n of A.notes||[]){const q=nts[nts.length-1];if(q&&n[0]-q[1]<.14&&Math.abs(n[2]-q[2])<=2&&n[1]-q[0]<2.6)q[1]=n[1];else nts.push([...n])}const slots=[];const sub=4;let vi=0;const len=A.en.length*A.dt;
 for(let b=0;b+1<bt.length;b++)for(let k=0;k<sub;k++){const t=bt[b]+(bt[b+1]-bt[b])*k/sub;if(t<1.2||t>len-.8)continue;slots.push({t,b,k,bar:Math.floor((b-A.down+4)/4),pos:((b-A.down+400)%4)*4+k})}
 chart.lh=null;if(!slots.length)return[];const step=(bt[bt.length-1]-bt[0])/(bt.length-1)/4;for(const n of nts){let lo=0,hi=slots.length-1;while(lo<hi){const m=(lo+hi)>>1;if(slots[m].t<n[0])lo=m+1;else hi=m}if(lo>0&&n[0]-slots[lo-1].t<slots[lo].t-n[0])lo--;if(Math.abs(slots[lo].t-n[0])<Math.min(.075,step*.62)&&(!slots[lo].v||n[1]-n[0]>slots[lo].v[1]-slots[lo].v[0]))slots[lo].v=n}
 const mw=[1,.12,.45,.12,.75,.12,.45,.14,.92,.12,.45,.12,.75,.12,.48,.18];for(const s of slots){s.x=[at(0,s.t),at(1,s.t),at(2,s.t),at(3,s.t)];s.on=Math.max(s.x[0],s.x[1]*.9,s.x[2],s.x[3]*.7);s.sc=.9*s.x[0]+.7*s.x[1]+.8*s.x[2]+.45*s.x[3]+(s.v?1.1:0)+mw[s.pos]*(lv<2?1.5:.8)}
 const bars=[];for(const s of slots)(bars[s.bar]=bars[s.bar]||[]).push(s);const E=bars.map(b=>b?b.reduce((a,s)=>{const i=Math.round((s.t-A.off)/A.dt);return a+(A.en[i]||0)},0)/b.length:0);const es=E.filter(Boolean).sort((a,b)=>a-b),E9=es[Math.floor(es.length*.85)]||1;
 let pick=[];const memo=[];for(let bi=0;bi<bars.length;bi++){const b=bars[bi];if(!b)continue;const dur=b.length*step,I=Math.min(1.15,E[bi]/E9);let want=Math.round(Math.min(R.nps[lv],KEYCAP[keys]*.62)*dur*(.45+.62*I));if(I<.12){want=0}
  const sig=Array(16).fill(0);for(const s of b)sig[s.pos]=s.sc;const ok=s=>s.on>.16||s.v;const allow=lv===0?s=>s.k===0:lv===1?s=>s.k%2===0:lv===2?s=>s.k%2===0||(s.v&&s.on>.5):()=>true;
  let use=null;if(b.length===16)for(let q=memo.length-1;q>=0&&q>memo.length-34;q--){const m=memo[q];let a=0,c=0,d=0;for(let i=0;i<16;i++){a+=m.sig[i]*sig[i];c+=m.sig[i]**2;d+=sig[i]**2}if(a/Math.sqrt(c*d+1e-9)>.955&&Math.abs(m.want-want)<=2){use=m;break}}
  let ch;if(use)ch=b.filter(s=>use.pos.includes(s.pos)&&ok(s));else{const c=b.filter(s=>allow(s)&&ok(s)).sort((x,y)=>y.sc-x.sc);ch=[];const minGap=1/R.peak[lv]*.98;for(const s of c){if(ch.length>=want)break;if(ch.some(q=>Math.abs(q.t-s.t)<minGap-.001))continue;ch.push(s)}ch.sort((x,y)=>x.t-y.t)}
  if(b.length===16&&!use)memo.push({sig,want,pos:ch.map(s=>s.pos),bi});const cp=use?use.bi:null;for(const s of ch){s.copy=cp;pick.push(s)}}
 // 칸 배정
 const out=[],last=Array(keys).fill(-9),hold=[];let hand=0,prev=Math.floor(keys/2),pp=0,streak=0;const laneAt={},use_=Array(keys).fill(0);const L=mode==='pump'?[0,1,2]:keys===5?[0,1,2]:keys===4?[0,1]:keys===3?[0,1]:[0],Rr=mode==='pump'?[2,3,4]:keys===5?[2,3,4]:keys===4?[2,3]:keys===3?[1,2]:[1];
 const pits=nts.map(n=>n[2]).sort((a,b)=>a-b),lo=pits[Math.floor(pits.length*.08)]||60,hi=pits[Math.floor(pits.length*.92)]||72;
 for(let i=0;i<pick.length;i++){const s=pick[i],t=s.t;for(let k=hold.length-1;k>=0;k--)if(hold[k].e<=t+.001)hold.splice(k,1);const busy=hold.map(h=>h.l);const hb=h=>hold.some(q=>q.h===h);const nx=i+1<pick.length?pick[i+1].t:t+4;const free=l=>!busy.includes(l)&&t-last[l]>=R.jack[lv]-.004;
  if(hold.length>=2)continue;let h=1-hand;if(hold.length)h=hb(0)?1:0;let tgt;if(s.v){tgt=(s.v[2]-lo)/Math.max(3,hi-lo)}else tgt=.5+.5*Math.sin((s.b*1.0+s.k*.25)*Math.PI/2+(s.bar%4)*.7);const st=Math.floor(SY[(s.copy!=null?s.copy:s.bar)%9999]*6),g=Math.floor(s.pos/(lv>2?1:2)); // 마디마다 모양을 다르게: 가락 따라, 오름 계단, 내림 계단, 지그재그, 안팎, 섞기
  if(seed&&st===1)tgt=(g%keys)/(keys-1||1);else if(seed&&st===2)tgt=1-(g%keys)/(keys-1||1);else if(seed&&st===3)tgt=g%2?.9-.2*((g>>1)%3):.1+.2*((g>>1)%3);else if(seed&&st===4)tgt=[0,1,.25,.75][g%4];else if(seed&&st===5)tgt=rnd();
  tgt=Math.max(0,Math.min(1,tgt))*(keys-1);
  let l=-1;if(s.copy!=null){const c=laneAt[s.copy+':'+s.pos];if(c!=null&&free(c)&&(!hold.length||(h?Rr:L).includes(c)))l=c}
  if(l<0){if(keys===1)l=free(0)?0:-1;else{let bs=-9;const set=keys===2?[0,1]:(h?Rr:L);const pool=set.concat([0,1,2,3,4].filter(q=>q<keys&&!set.includes(q)));for(const q of pool){if(!free(q))continue;if(hold.length&&!set.includes(q)&&keys>2)continue;let v=-Math.abs(q-tgt)*(lv?.55:.3)+rnd()*(lv?.5:.7)-(use_[q]/Math.max(1,out.length)-1/keys)*2.4;if(!set.includes(q))v-=1.4;if(q===prev)v-=keys===2?.9:.75;if(t-last[q]<.45)v-=.5;if(mode==='pump'){if(q===2)v+=(rnd()<.55?.15:-.35);if(lv<2&&((prev===0&&q===3)||(prev===4&&q===1)))v-=1.2}if(s.x[0]>.8&&keys>=4&&(q===1||q===keys-2))v+=.15;if(v>bs){bs=v;l=q}}}}
  if(l<0)continue;const n={t:+t.toFixed(3),l,d:0,v:s.v?1:0};let end=t;const due=t-(chart.lh==null?t-step*20:chart.lh)>step*32&&s.pos%8===0;if((s.v||due)&&R.hold[lv]>0){const e=due&&!(s.v&&s.v[1]-t>step*6)?t+step*(s.pos?6:10):Math.min(s.v[1],t+step*18),du=e-t;if(du>=step*2.9&&rnd()<R.hold[lv]&&(keys>1||nx-t>step*3)){let D=(Math.round(du/step/2)*2-.5)*step;if(keys===1)D=Math.min(D,nx-t-step*1.4);if(D>=step*1.4){n.d=+D.toFixed(3);end=t+n.d;chart.lh=end}}}
  out.push(n);use_[l]++;last[l]=end;laneAt[s.bar+':'+s.pos]=l;const hh=keys===2?l:(L.includes(l)&&Rr.includes(l)?h:Rr.includes(l)?1:0);if(n.d)hold.push({l,e:end,h:hh});hand=hh;prev=l;
  // 같이 치기: 강한 자리에서만, 한 번에 두 개까지
  if(keys>1&&!hold.length&&!n.d&&s.on>.62&&(s.pos===0||s.pos===8||s.x[2]+s.x[0]>1.5||(s.v&&s.pos%4===0))&&rnd()<R.chord[lv]*3.2&&nx-t>1/R.peak[lv]){const o=mode==='pump'?[4,3,-1,1,0][l]:keys-1-l;let q=o;if(q===l||q<0)q=l===0?keys-1:0;if(free(q)&&q!==l){out.push({t:n.t,l:q,d:0});last[q]=t}}}
 return out}
// 유튜브용: 두드린 박자로 만드는 반주 없는 분석값
function fake(bpm,first,len){const P=60/bpm,beats=[];let t=first;while(t>P)t-=P;for(;t<len;t+=P)beats.push(t);const n=Math.floor(len*100),fl=[0,1,2,3].map(()=>new Array(n).fill(0)),en=new Array(n).fill(60),d0=((Math.round((first-beats[0])/P)%4)+4)%4,r=rng(Math.round(bpm*7)),notes=[];const pat=[];for(let p=0;p<6;p++)pat.push([...Array(16)].map((_,i)=>i%4===0?1:i%2===0?(r()<.6?.7:.2):(r()<.28?.6:0)));
 beats.forEach((b,i)=>{const bar=Math.floor((i-d0+4)/4),q=((i-d0)%4+4)%4,P4=pat[[0,0,1,0,2,2,3,1,4,4,1,5][bar%12]];for(let k=0;k<4;k++){const v=P4[q*4+k],f=Math.round((b+P*k/4)*100);if(f<n){fl[2][f]=Math.round(v*50);if(k===0)fl[0][f]=q%2?25:50;}}const phase=bar%8;if(q%2===0&&phase>=2)notes.push([b,b+P*(phase===7&&q===2?2:1.0),60+((bar*5+q*3)%12)])});
 return{bpm,steady:true,beats,down:d0,key:[0,0],notes,lines:[],how:'tap',fl,off:0,dt:.01,en,mel:[]}}
const X={LV,JUDGE:LVI.map(i=>JUDGE[i]),RULE:JUDGE,analyze,chart,fake,parseAsr,breakLines,alignLyrics,parseLrc,spec,beats,melody,notes,key};
if(typeof module!=='undefined')module.exports=X;else G.Core=X;
if(typeof WorkerGlobalScope!=='undefined'&&G instanceof WorkerGlobalScope)G.onmessage=e=>{try{const d=e.data;G.postMessage({ok:1,r:X.analyze(d.inst,d.voc,d.sr,d.asr,d.lyr)})}catch(x){G.postMessage({ok:0,e:String(x&&x.stack||x)})}};
})(typeof self!=='undefined'?self:globalThis);
