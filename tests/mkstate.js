// node tests/mkstate.js "<scramble>" <kind> <step>  ->  JSON {fc:[54 face indices], steps:[labels]}
// kind: ok | noundo | skip | twice ; step: 1-based step where the mistake happens; ok = stop after <step> steps
const fs=require('fs'),path=require('path'),R=path.join(__dirname,'..','src');
const C=new Function(fs.readFileSync(path.join(R,'cube.js'),'utf8')+';return {applyAlg,solvedState,trace,invAlg,LOC,normCenters};')();
const html=fs.readFileSync(path.join(R,'index.src.html'),'utf8');
const ALG=JSON.parse(('{'+html.match(/const ALG=\{([^}]*)\}/)[1]+'}').replace(/(\w+):"/g,'"$1":"'));
const SETUP=JSON.parse(html.match(/const SETUP=(\{.*?\});/)[1]);
const [scr,kind,stepS]=process.argv.slice(2),k=+stepS;
let st=C.applyAlg(C.solvedState(),scr);const me=C.trace(st,'e'),mc=C.trace(st,'c'),steps=[];
const add=(t,i)=>{const su=SETUP[t][i]||'';steps.push({su,a:ALG[t==='e'?'T':'Y']});};
me.forEach(i=>add('e',i));if(me.length%2)steps.push({su:'',a:ALG.Ra});mc.forEach(i=>add('c',i));
const full=x=>(x.su?x.su+' ':'')+x.a+(x.su?' '+C.invAlg(x.su):'');
const N=kind==='ok'?k:Math.min(steps.length,k+2);
for(let j=0;j<N;j++){const x=steps[j];
  if(j===k-1&&kind==='noundo'){st=C.applyAlg(st,(x.su?x.su+' ':'')+x.a);continue;}
  if(j===k-1&&kind==='skip')continue;
  st=C.applyAlg(st,full(x));if(j===k-1&&kind==='twice')st=C.applyAlg(st,full(x));}
st=C.normCenters(st);console.log(JSON.stringify({fc:st.map(id=>C.LOC[id].fi),n:steps.length,hasSetup:steps.map(x=>!!x.su)}));
