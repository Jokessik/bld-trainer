# Проверки 3D-кубика со свайпами (режим «Кубик на экране»): python3 tests/swipe.py
import asyncio,sys,math
from playwright.async_api import async_playwright
URL='file://'+__import__('os').path.abspath(__file__).rsplit('/tests/',1)[0]+'/src/artifact.html'
JS=r"""
window.T={
 ctr(el){const r=el.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2];},
 els(){const a=[];document.querySelectorAll('#ev-3d .pst').forEach(e=>a[+e.dataset.loc]=e);return a;},
 fire(type,x,y,id){const t=document.elementFromPoint(x,y)||document.getElementById('ev-3d');t.dispatchEvent(new PointerEvent(type,{clientX:x,clientY:y,pointerId:id||1,bubbles:true,pointerType:'touch',isPrimary:(id||1)===1}));},
 swipe(x,y,dx,dy){this.fire('pointerdown',x,y);this.fire('pointermove',x+dx*.5,y+dy*.5);this.fire('pointermove',x+dx,y+dy);this.fire('pointerup',x+dx,y+dy);},
 reset(){const B=window.__bld;B.ex.mv.length=0;B.evc.set(B.solvedState(),-1);},
 // every visible sticker, 8 screen directions: the sticker under the finger must move the way the finger went
 sweep(){const B=window.__bld,els=this.els(),bad=[];let n=0,none=0;
  const M=new DOMMatrix(getComputedStyle(document.querySelector('#ev-3d .pcube')).transform),proj=v=>{const p=M.transformPoint(new DOMPoint(v[0],-v[1],v[2],0));return [p.x,p.y];};
  for(let loc=0;loc<54;loc++){const c=this.ctr(els[loc]);const hit=document.elementFromPoint(c[0],c[1]);if(!hit||hit.closest('.pst')!==els[loc])continue;
   for(let a=0;a<8;a++){const ang=a*Math.PI/4,dx=Math.cos(ang)*40,dy=Math.sin(ang)*40;this.reset();this.swipe(c[0],c[1],dx,dy);const m=B.ex.mv[0];n++;
    if(!m){none++;continue;}
    const N={R:[1,0,0],L:[-1,0,0],U:[0,1,0],D:[0,-1,0],F:[0,0,1],B:[0,0,-1],M:[-1,0,0],E:[0,-1,0],S:[0,0,1]}[m[0]],sg=m[1]==="'"?1:-1,
      L0=B.LOC[loc],sp=L0.p.map((v,j)=>v+.5*L0.n[j]),cr=[N[1]*sp[2]-N[2]*sp[1],N[2]*sp[0]-N[0]*sp[2],N[0]*sp[1]-N[1]*sp[0]].map(v=>v*sg),
      nn=L0.n,vd=cr[0]*nn[0]+cr[1]*nn[1]+cr[2]*nn[2],d=proj(cr.map((v,j)=>v-vd*nn[j])),cs=(d[0]*dx+d[1]*dy)/(Math.hypot(d[0],d[1])*40);
    if(!(cs>0.25))bad.push([loc,a,m,cs.toFixed(2)]);}}
  this.reset();return {n,none,bad:bad.slice(0,8),nb:bad.length};},
 paintOk(){const B=window.__bld,st=B.applyAlg(B.ex.vst,B.ex.mv.join(' ')),els=this.els(),probe=document.createElement('i');document.body.appendChild(probe);let bad=0;
  els.forEach((el,i)=>{probe.style.background=B.COL[B.LOC[st[i]].fi];if(getComputedStyle(el.firstChild).backgroundColor!==getComputedStyle(probe).backgroundColor)bad++;});probe.remove();
  return {bad,same:B.evc.st.every((v,i)=>v===st[i])};}
};"""
async def main():
    fails=[]
    def check(c,msg):
        print(('ok   ' if c else 'FAIL ')+msg)
        if not c:fails.append(msg)
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg=await (await b.new_context(viewport={'width':390,'height':844})).new_page()
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:200]))
        await pg.goto(URL);await pg.evaluate("localStorage.clear();localStorage.setItem('bld-intro','1')");await pg.reload();await pg.wait_for_timeout(400)
        await pg.click('#tabs [data-t="alg"]');await pg.click('#al-sect [data-v="ex"]');await pg.click('#ex-cube [data-v="virt"]');await pg.click('#ex-pad');await pg.wait_for_timeout(300)
        await (await pg.query_selector('#ev-3d')).scroll_into_view_if_needed()
        await pg.evaluate(JS)
        # 1. direction of every swipe from many viewpoints, including from below and upside down
        views=[(-30,-40),(-30,50),(-30,140),(-30,-130),(30,-40),(35,130),(-60,20),(-15,-80),(160,-40),(200,60)]
        for rx,ry in views:
            await pg.evaluate(f"window.__bld.evc.view({rx},{ry})")
            r=await pg.evaluate("T.sweep()")
            check(r['nb']==0 and r['n']>=8*20 and r['none']<=r['n']*0.02,f"view {rx},{ry}: {r['n']} swipes, wrong {r['nb']}, no turn {r['none']} (edge-on faces) {r['bad']}")
        await pg.evaluate("window.__bld.evc.view(-30,-40)")
        # 2. painted colours match the model after animated random swipes
        import random;random.seed(5)
        for k in range(25):
            loc,ang=await pg.evaluate("(()=>{const els=T.els(),v=[];for(let i=0;i<54;i++){const c=T.ctr(els[i]),h=document.elementFromPoint(c[0],c[1]);if(h&&h.closest('.pst')===els[i])v.push(i);}return [v[Math.floor(Math.random()*v.length)],Math.random()*6.28];})()")
            await pg.evaluate(f"(()=>{{const c=T.ctr(T.els()[{loc}]);T.swipe(c[0],c[1],Math.cos({ang})*40,Math.sin({ang})*40);}})()")
            await pg.wait_for_timeout(420)
        r=await pg.evaluate("T.paintOk()");check(r['bad']==0 and r['same'],f"25 animated swipes: colours match the model ({r})")
        # 3. fast swipes queue up and none are lost
        await pg.evaluate("T.reset()")
        for k in range(8):
            await pg.evaluate("(()=>{const c=T.ctr(T.els()[23]);T.swipe(c[0],c[1],0,-40);})()")
        await pg.wait_for_timeout(2600)
        r=await pg.evaluate("T.paintOk()");mv=await pg.evaluate("window.__bld.ex.mv.join(' ')")
        check(r['bad']==0 and r['same'] and mv=='',f"8 fast R swipes = back to solved, all animated ({r}, moves '{mv}')")
        # 4. undo animates back
        await pg.evaluate("T.reset()");await pg.evaluate("(()=>{const c=T.ctr(T.els()[19]);T.swipe(c[0],c[1],-40,0);})()");await pg.wait_for_timeout(400)
        await pg.click('#ev-del');await pg.wait_for_timeout(450);r=await pg.evaluate("T.paintOk()")
        check(r['bad']==0 and await pg.evaluate("window.__bld.evc.st.every((v,i)=>v===i)"),'erase turns the last move back')
        # 5. two fingers: outer layer + middle
        await pg.evaluate("T.reset()")
        m=await pg.evaluate("""(()=>{const a=T.ctr(T.els()[23]),b=T.ctr(T.els()[22]);T.fire('pointerdown',a[0],a[1],1);T.fire('pointerdown',b[0],b[1],2);T.fire('pointermove',a[0],a[1]-20,1);T.fire('pointermove',a[0],a[1]-40,1);T.fire('pointerup',a[0],a[1]-40,1);T.fire('pointerup',b[0],b[1]-40,2);return window.__bld.ex.mv.join(' ');})()""")
        check(m=='r',f'two fingers on right column and middle, up = r (got {m})')
        # 6. dragging outside the cube turns the view, not a layer
        await pg.evaluate("T.reset()")
        tr0=await pg.evaluate("document.querySelector('#ev-3d .pcube').style.transform")
        await pg.evaluate("(()=>{const r=document.getElementById('ev-3d').getBoundingClientRect();T.fire('pointerdown',r.left+6,r.top+6);T.fire('pointermove',r.left+60,r.top+10);T.fire('pointerup',r.left+60,r.top+10);})()")
        tr1=await pg.evaluate("document.querySelector('#ev-3d .pcube').style.transform")
        check(tr0!=tr1 and await pg.evaluate("window.__bld.ex.mv.length")==0,'drag on empty space rotates the view only')
        # 7. a tap without moving does nothing
        await pg.evaluate("(()=>{const c=T.ctr(T.els()[22]);T.fire('pointerdown',c[0],c[1]);T.fire('pointermove',c[0]+5,c[1]+3);T.fire('pointerup',c[0]+5,c[1]+3);})()")
        check(await pg.evaluate("window.__bld.ex.mv.length")==0,'small wobble under the threshold is not a turn')
        check(not errs,'no JS errors '+str(errs))
        await b.close()
    print('FAILED' if fails else 'ALL OK',len(fails));sys.exit(1 if fails else 0)
asyncio.run(main())
