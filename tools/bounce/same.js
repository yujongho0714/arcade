// 같이 하기 시험: 두 폰이 따로 계산해도 판이 똑같은지 (node tools/bounce/same.js)
const C=require('../../bounce/core.js');let n=0;
for(let g=0;g<30;g++){let S=C.make([['f','e'],['w','g'],['f','w']][g%3],100+g);while(S.ph!=='lose'&&S.ph!=='win'&&n<5000){if(S.ph==='card'&&!S.of)S.of=C.offer(S);const s=C.pack(S),A=C.unpack(s),B=C.unpack(s);for(const q of[A,B]){if(q.ph==='card'){const c=q.of[g%q.of.length];q.of=null;C.pick(q,c)}else{C.shoot(q,n*1.37,.5+n%3*.25,q.ult>=C.B.ultNeed);C.settle(q);C.foe(q)}}if(C.pack(A)!==C.pack(B))throw Error('다름 '+g+' '+n);S=A;n++}}
console.log('맞음: 판 30개, '+n+'번 모두 같음, 한 번 보내는 글자',C.pack(C.make(['f','w'],1)).length);
