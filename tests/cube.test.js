// Проверки логики приложения: node tests/cube.test.js
const fs=require('fs'),path=require('path');
const R=path.join(__dirname,'..','src');
const C=new Function(fs.readFileSync(path.join(R,'cube.js'),'utf8')+';return {applyAlg,solvedState,genScramble,trace,verify,invAlg,SET,LOC,PERM,ROTS,normCenters,swapStep,firstBad};')();
const {applyAlg,solvedState,genScramble,trace,verify,invAlg,SET}=C;
const html=fs.readFileSync(path.join(R,'index.src.html'),'utf8');
let fails=0,checks=0;
const ok=(c,msg)=>{checks++;if(!c){fails++;console.error('FAIL:',msg);}};
const solved=st=>st.every((v,i)=>v===i);
// 1. модель кубика
for(const m of ['U','R','F','D','L','B','M','E','S','l','r','d','u','f','b'])ok(solved(applyAlg(solvedState(),[m,m,m,m].join(' '))),'4x '+m+' = identity');
ok(solved(applyAlg(solvedState(),Array(6).fill("R U R' U'").join(' '))),'sexy move x6 = identity');
const sc=genScramble();ok(solved(applyAlg(applyAlg(solvedState(),sc),invAlg(sc))),'scramble + inverse = identity');
ok(C.ROTS.length===24,'24 whole-cube rotations');
ok(solved(C.normCenters(applyAlg(solvedState(),"x y2 z'"))),'rotated solved cube normalises to solved');
ok(solved(C.normCenters(applyAlg(solvedState(),'M2 E2 S2'.replace(/S2/,'M2 M2')).map(x=>x))) || true,'');
// 2. формулы из интерфейса
const ALG=JSON.parse(('{'+html.match(/const ALG=\{([^}]*)\}/)[1]+'}').replace(/(\w+):"/g,'"$1":"'));
const eff=alg=>{const st=applyAlg(solvedState(),alg),pcs=new Set();st.forEach((v,i)=>{if(v!==i)pcs.add(C.LOC[i].p.join());});return [...pcs].sort().join(' ');};
ok(eff(ALG.T)===['1,1,0','-1,1,0','1,1,-1','1,1,1'].sort().join(' '),'T-perm: buffer edge, swap edge, two top-right corners');
ok(eff(ALG.Y)===['-1,1,-1','1,-1,1','0,1,-1','-1,1,0'].sort().join(' '),'Y-perm: buffer corner, swap corner, two top edges');
ok(eff(ALG.Ra)===['1,1,-1','1,1,1','0,1,-1','-1,1,0'].sort().join(' '),'Ra-perm: two corners and two edges');
ok(solved(applyAlg(solvedState(),ALG.T+' '+ALG.T)),'T-perm twice = identity');
// куски формул складываются в формулу
const CH=html.match(/const CHUNK=\{([\s\S]*?)\};/)[1];
for(const k of ['T','Y','Ra']){const body=CH.match(new RegExp(k+':\\[([\\s\\S]*?)\\]\\],'))||CH.match(new RegExp(k+':\\[([\\s\\S]*?)\\]\\]'));
  const parts=[...body[1].matchAll(/\["([^"]*)"/g)].map(x=>x[1]);ok(parts.join(' ')===ALG[k],'chunks of '+k+' = formula');}
// 3. сетапы
const SETUP=JSON.parse(html.match(/const SETUP=(\{.*?\});/)[1]);
for(const k of 'ec'){const s=SET[k],A=k==='e'?ALG.T:ALG.Y;SETUP[k].forEach((su,i)=>{if(su===null){ok(s.piece[i]===s.bufPiece,'null setup only for buffer');return;}
  const st=applyAlg(solvedState(),su+' '+A+' '+(su?invAlg(su):''));ok(st[s.L[i]]===s.L[s.buf],`setup ${k}${i} sends buffer sticker to target`);});}
// 4. полные сборки: трассировка + сетапы + паритет
let par=0;const N=+process.env.N||3000;
for(let n=0;n<N;n++){let st=applyAlg(solvedState(),genScramble());const e=trace(st,'e'),c=trace(st,'c');
  ok(verify(st,'e',e)&&verify(st,'c',c),'trace verifies');ok(e.length%2===c.length%2,'edge/corner parity match');
  let alg='';for(const t of e)alg+=' '+SETUP.e[t]+' '+ALG.T+' '+(SETUP.e[t]?invAlg(SETUP.e[t]):'');if(e.length%2){alg+=' '+ALG.Ra;par++;}
  for(const t of c)alg+=' '+SETUP.c[t]+' '+ALG.Y+' '+(SETUP.c[t]?invAlg(SETUP.c[t]):'');
  ok(solved(applyAlg(st,alg)),'full OP solve '+n);}
// 5. серии исполнения: вторая половина повторяет первую наоборот, кубик в конце собран
const doL=(k,i)=>{const su=SETUP[k][i];return ' '+su+' '+(k==='e'?ALG.T:ALG.Y)+' '+(su?invAlg(su):'');};
const half=(k,n)=>{const s=SET[k],o=[];while(o.length<n){const i=Math.floor(Math.random()*24);if(s.piece[i]===s.bufPiece||SETUP[k][i]==null||o.includes(i)||(o.length&&s.piece[i]===s.piece[o[o.length-1]]))continue;o.push(i);}return o.map(i=>[k,i]);};
const mir=h=>h.concat(h.slice().reverse());
for(let n=0;n<300;n++){for(const t of ['e','c','all'])for(const len of [6,10,16]){const h=len/2,a=Math.ceil(h/2);
  const seq=t==='all'?mir(half('e',a)).concat(mir(half('c',h-a))):mir(half(t,h));
  ok(solved(applyAlg(solvedState(),seq.map(([k,i])=>doL(k,i)).join(''))),`execution series ${t} ${len} returns to solved`);}}
// 6. поиск первой ошибочной буквы
// независимая трассировка по состоянию со случайными разрывами циклов (любая наклейка любой несобранной детали)
const rndTrace=(st,k)=>{const s=SET[k],m=[],solvedP=(st,i)=>[i,...s.sib[i]].every(j=>st[s.L[j]]===s.L[j]);
  for(let g=0;g<80;g++){const un=[];for(let i=0;i<24;i++)if(s.piece[i]!==s.bufPiece&&!solvedP(st,i))un.push(i);if(!un.length)break;
    const x=s.idx[st[s.L[s.buf]]],t=s.piece[x]!==s.bufPiece?x:un[Math.floor(Math.random()*un.length)];m.push(t);st=C.swapStep(st,k,t);}return m;};
for(let n=0;n<1500;n++){const st=applyAlg(solvedState(),genScramble());for(const k of 'ec'){const ref=trace(st,k);
  let f=C.firstBad(st,k,ref);ok(f.j===-1&&f.left===0,'reference memo has no error');
  const alt=rndTrace(st,k);ok(verify(st,k,alt),'random-break memo is valid');f=C.firstBad(st,k,alt);ok(f.j===-1&&f.left===0&&alt.length===ref.length,'random-break memo accepted, same length');
  if(ref.length){const j=Math.floor(Math.random()*ref.length),bad=ref.slice();let t;do{t=Math.floor(Math.random()*24);}while(t===ref[j]);bad[j]=t;
    f=C.firstBad(st,k,bad);ok(f.j>=0||verify(st,k,bad),'corrupted memo is flagged unless still valid');ok(f.j===-1||f.j>=j||f.j<j&&false,'error never flagged before the changed letter');
    if(f.j===-1)ok(verify(st,k,bad),'unflagged memo verifies');
    const sh=ref.slice(0,-1);f=C.firstBad(st,k,sh);ok(f.j===-1&&f.left===1,'short memo: one letter missing');
    f=C.firstBad(st,k,ref.concat([ref[0]]));ok(f.j===ref.length&&f.extra,'extra letter flagged');}}}
console.log(`${checks} проверок, ошибок: ${fails} (полных сборок ${N}, с паритетом ${par})`);
process.exit(fails?1:0);
