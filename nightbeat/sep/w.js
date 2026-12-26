// 목소리와 반주 나누기 (이 기기 안에서만 돈다). Spleeter 2stems(MIT) + onnxruntime-web(MIT)
importScripts('ort.wasm.min.js');
const N=4096,H=1024,F=512,B=1024,SH=new Float32Array(N/2),CO=new Float32Array(N/2),RV=new Uint16Array(N),WN=new Float32Array(N);
for(let i=0;i<N/2;i++){CO[i]=Math.cos(2*Math.PI*i/N);SH[i]=-Math.sin(2*Math.PI*i/N)}for(let i=0;i<N;i++){let r=0;for(let b=0;b<12;b++)r|=(i>>b&1)<<(11-b);RV[i]=r;WN[i]=.5-.5*Math.cos(2*Math.PI*i/N)}
function fft(re,im,inv){for(let i=0;i<N;i++){const j=RV[i];if(j>i){let t=re[i];re[i]=re[j];re[j]=t;t=im[i];im[i]=im[j];im[j]=t}}for(let s=2;s<=N;s<<=1){const h=s>>1,k=N/s;for(let i=0;i<N;i+=s)for(let j=0,q=0;j<h;j++,q+=k){const c=CO[q],d=inv?-SH[q]:SH[q],a=i+j,b=a+h,x=re[b]*c-im[b]*d,y=re[b]*d+im[b]*c;re[b]=re[a]-x;im[b]=im[a]-y;re[a]+=x;im[a]+=y}}}
async function get(u,cb){const r=await fetch(u);if(!r.ok)throw Error(u+' '+r.status);const n=+r.headers.get('content-length')||2e7,q=r.body.getReader(),P=[];let g=0;for(;;){const{done,value}=await q.read();if(done)break;P.push(value);g+=value.length;cb(Math.min(1,g/n))}const o=new Uint8Array(g);let p=0;for(const x of P){o.set(x,p);p+=x.length}return o}
onmessage=async e=>{try{const{l,r}=e.data,n=l.length;ort.env.wasm.wasmPaths=new URL('./',location.href).href;ort.env.wasm.numThreads=self.crossOriginIsolated?Math.min(4,navigator.hardwareConcurrency||2):1;ort.env.wasm.proxy=false;
 const S=[];for(const[i,f]of['v.onnx','a.onnx'].entries()){const b=await get(f,p=>postMessage({step:'model',pct:Math.round((i+p)*50)}));S.push(await ort.InferenceSession.create(b,{executionProviders:['wasm']}))}
 const vl=new Float32Array(n),vr=new Float32Array(n),ws=new Float32Array(n),T=Math.ceil((n+N)/H),re=new Float32Array(N),im=new Float32Array(N);let t0=0;
 // 앞뒤가 이어지게 32칸씩 겹쳐서 돌린다
 const OV=32,ST=F-OV*2;for(;t0<T;t0+=ST){const x=new Float32Array(2*F*B),RE=new Float32Array(F*N),IM=new Float32Array(F*N);
  for(let f=0;f<F;f++){const s=(t0+f-OV)*H-(N-H);re.fill(0);im.fill(0);if(s<n&&s+N>0)for(let i=0;i<N;i++){const k=s+i;if(k>=0&&k<n){re[i]=l[k]*WN[i];im[i]=r[k]*WN[i]}}fft(re,im);RE.set(re,f*N);IM.set(im,f*N);
   for(let k=0;k<B;k++){const m=(N-k)&(N-1),a=(re[k]+re[m])/2,b=(im[k]-im[m])/2,c=(im[k]+im[m])/2,d=(re[m]-re[k])/2;x[f*B+k]=Math.hypot(a,b);x[(F+f)*B+k]=Math.hypot(c,d)}}
  const t=new ort.Tensor('float32',x,[2,1,F,B]),o=[];for(const s of S){const q=await s.run({x:t});o.push((q.y||q[s.outputNames[0]]).data)}
  const ML=new Float32Array(N/2+1),MR=new Float32Array(N/2+1);
  for(let f=OV;f<F-OV;f++){const s=(t0+f-OV)*H-(N-H);if(s>=n)break;for(let k=0;k<B;k++){let i=f*B+k,v=o[0][i]**2,a=o[1][i]**2;ML[k]=(v+1e-10)/(v+a+2e-10);i=(F+f)*B+k;v=o[0][i]**2;a=o[1][i]**2;MR[k]=(v+1e-10)/(v+a+2e-10)}let sl=0,sr=0;for(let k=B-200;k<B;k++){sl+=ML[k];sr+=MR[k]}for(let k=B;k<=N/2;k++){ML[k]=sl/200;MR[k]=sr/200}
   for(let k=0;k<=N/2;k++){const m=(N-k)&(N-1),R0=RE[f*N+k],I0=IM[f*N+k],R1=RE[f*N+m],I1=IM[f*N+m],a=(R0+R1)/2*ML[k],b=(I0-I1)/2*ML[k],c=(I0+I1)/2*MR[k],d=(R1-R0)/2*MR[k];re[k]=a-d;im[k]=b+c;if(m!==k){re[m]=a+d;im[m]=c-b}}
   fft(re,im,1);for(let i=0;i<N;i++){const k=s+i;if(k>=0&&k<n){const w=WN[i]/N;vl[k]+=re[i]*w;vr[k]+=im[i]*w;ws[k]+=WN[i]*WN[i]}}}
  postMessage({step:'sep',pct:Math.min(100,Math.round(100*(t0+ST)/T))})}
 for(let i=0;i<n;i++){const w=ws[i]>1e-3?1/ws[i]:0;vl[i]*=w;vr[i]*=w}postMessage({ok:1,vl,vr},[vl.buffer,vr.buffer])}catch(x){postMessage({err:String(x&&x.stack||x)})}};
