const FACES='URFDLB';
const NORM={U:[0,1,0],R:[1,0,0],F:[0,0,1],D:[0,-1,0],L:[-1,0,0],B:[0,0,-1]};
function posOf(f,r,c){switch(f){
case 'U':return [c-1,1,r-1];case 'F':return [c-1,1-r,1];case 'R':return [1,1-r,1-c];
case 'B':return [1-c,1-r,-1];case 'L':return [-1,1-r,c-1];default:return [c-1,-1,1-r];}}
const LOC=[],KEY={};
for(let fi=0;fi<6;fi++){const f=FACES[fi];for(let r=0;r<3;r++)for(let c=0;c<3;c++){const p=posOf(f,r,c),n=NORM[f];LOC.push({f,fi,r,c,p,n});KEY[p.concat(n).join()]=fi*9+r*3+c;}}
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
const rotCW=(v,n)=>{const x=cross(n,v),d=dot(n,v);return [n[0]*d-x[0],n[1]*d-x[1],n[2]*d-x[2]];};
const PERM={};
for(const f of FACES){const n=NORM[f],P=[];for(let i=0;i<54;i++){const L=LOC[i];P[i]=dot(L.p,n)===1?KEY[rotCW(L.p,n).concat(rotCW(L.n,n)).join()]:i;}PERM[f]=P;}
const MDEF={M:[[-1,0,0],p=>p[0]===0],E:[[0,-1,0],p=>p[1]===0],S:[[0,0,1],p=>p[2]===0],l:[[-1,0,0],p=>p[0]<=0],r:[[1,0,0],p=>p[0]>=0],d:[[0,-1,0],p=>p[1]<=0],u:[[0,1,0],p=>p[1]>=0],f:[[0,0,1],p=>p[2]>=0],b:[[0,0,-1],p=>p[2]<=0]};
for(const f of FACES)MDEF[f]=[NORM[f],p=>dot(p,NORM[f])===1];
for(const m in MDEF){if(PERM[m])continue;const [n,pr]=MDEF[m],P=[];for(let i=0;i<54;i++){const L=LOC[i];P[i]=pr(L.p)?KEY[rotCW(L.p,n).concat(rotCW(L.n,n)).join()]:i;}PERM[m]=P;}
const invAlg=a=>a.trim().split(/\s+/).filter(Boolean).reverse().map(t=>t[1]==='2'?t:t[1]==="'"?t[0]:t+"'").join(' ');
const solvedState=()=>Array.from({length:54},(_,i)=>i);
function applyAlg(st,alg){for(const t of alg.trim().split(/\s+/)){if(!t)continue;const f=t[0],k=t[1]==="'"?3:t[1]==='2'?2:1;for(let j=0;j<k;j++){const P=PERM[f],ns=new Array(54);for(let i=0;i<54;i++)ns[P[i]]=st[i];st=ns;}}return st;}
function genScramble(n=22){const ax={U:0,D:0,R:1,L:1,F:2,B:2},out=[];let a=null,b=null;while(out.length<n){const f=FACES[Math.floor(Math.random()*6)];if(f===a)continue;if(b&&ax[f]===ax[a]&&f===b)continue;out.push(f+["","'","2"][Math.floor(Math.random()*3)]);b=a;a=f;}return out.join(' ');}
/* Speffz order U L F R B D; corners TL TR BR BL, edges top right bottom left */
const CL=[],EL=[];
for(const f of 'ULFRBD'){const fi=FACES.indexOf(f);for(const [r,c] of [[0,0],[0,2],[2,2],[2,0]])CL.push(fi*9+r*3+c);for(const [r,c] of [[0,1],[1,2],[2,1],[1,0]])EL.push(fi*9+r*3+c);}
const SET={c:{L:CL,buf:0},e:{L:EL,buf:1}};
for(const k of 'ce'){const s=SET[k];s.idx={};s.L.forEach((loc,i)=>s.idx[loc]=i);s.piece=s.L.map(loc=>LOC[loc].p.join());
 s.sib=s.L.map((loc,i)=>s.L.map((_,j)=>j).filter(j=>j!==i&&s.piece[j]===s.piece[i]));
 s.orbit=i=>{if(k==='e')return [i,s.sib[i][0]];const p=LOC[s.L[i]].p,out=[i];let cur=i;for(let m=0;m<2;m++){const n=LOC[s.L[cur]].n;cur=s.sib[i].concat([i]).find(j=>j!==cur&&!out.includes(j)&&dot(cross(n,LOC[s.L[j]].n),p)>0);out.push(cur);}return out;};
 s.bufPiece=s.piece[s.buf];}
function at(st,k,i){const s=SET[k];return s.idx[st[s.L[i]]];}
function pieceSolved(st,k,i){const s=SET[k];return [i].concat(s.sib[i]).every(j=>st[s.L[j]]===s.L[j]);}
function trace(st,k){const s=SET[k],seen=new Set([s.bufPiece]),memo=[];let cur=s.buf,start=s.bufPiece,first=true;
 for(let guard=0;guard<60;guard++){const x=at(st,k,cur);
  if(s.piece[x]===start){if(!first)memo.push(x);
   let nx=-1;for(let i=0;i<24;i++){if(!seen.has(s.piece[i])&&!pieceSolved(st,k,i)){nx=i;break;}}
   if(nx<0)break;memo.push(nx);seen.add(s.piece[nx]);start=s.piece[nx];first=false;cur=nx;}
  else{memo.push(x);seen.add(s.piece[x]);cur=x;}}
 return memo;}
function verify(st,k,memo){const s=SET[k];st=st.slice();const bo=s.orbit(s.buf);
 for(const t of memo){if(s.piece[t]===s.bufPiece)return false;const to=s.orbit(t);for(let m=0;m<bo.length;m++){const a=s.L[bo[m]],b=s.L[to[m]];[st[a],st[b]]=[st[b],st[a]];}}
 return s.L.every(loc=>st[loc]===loc);}
/* one memo letter: swap the buffer piece with the target piece, as the solve does */
function swapStep(st,k,t){const s=SET[k],bo=s.orbit(s.buf),to=s.orbit(t);st=st.slice();for(let m=0;m<bo.length;m++){const a=s.L[bo[m]],b=s.L[to[m]];[st[a],st[b]]=[st[b],st[a]];}return st;}
/* first wrong letter: every correct letter shortens the remaining memo by exactly one */
function firstBad(st,k,memo){const s=SET[k];let o=trace(st,k).length;
 for(let j=0;j<memo.length;j++){const t=memo[j],h=st[s.L[s.buf]],x=s.idx[h],exp=s.piece[x]===s.bufPiece?-1:x;
  if(o===0)return {j,left:0,exp,extra:true};
  if(s.piece[t]===s.bufPiece)return {j,left:o,exp};
  const n=swapStep(st,k,t),o2=trace(n,k).length;if(o2!==o-1)return {j,left:o,exp};st=n;o=o2;}
 return {j:-1,left:o,exp:-1};}
/* whole-cube rotations: bring a cube with displaced centres back to white on top, green in front */
MDEF.x=[NORM.R,()=>true];MDEF.y=[NORM.U,()=>true];MDEF.z=[NORM.F,()=>true];
for(const m of 'xyz'){const [n,pr]=MDEF[m],P=[];for(let i=0;i<54;i++){const L=LOC[i];P[i]=KEY[rotCW(L.p,n).concat(rotCW(L.n,n)).join()];}PERM[m]=P;}
const ROTS=(()=>{const seen=new Map(),q=[''];seen.set(solvedState().join(),'');while(q.length){const a=q.shift();for(const m of ['x','y','z']){const b=(a+' '+m).trim(),k=applyAlg(solvedState(),b).join();if(!seen.has(k)){seen.set(k,b);q.push(b);}}}return [...seen.values()];})();
function normCenters(st){for(const r of ROTS){const ns=r?applyAlg(st,r):st;if([4,13,22,31,40,49].every(c=>ns[c]===c))return ns;}return st;}
