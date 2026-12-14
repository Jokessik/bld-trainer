"""Смоук-тест страницы в Chrome: python3 tests/smoke.py
Открывает собранный src/artifact.html, проходит все вкладки и режимы, сканирует кубик
по сгенерированным фото и проверяет поиск ошибки посреди сборки. Падает при ошибках JS."""
import asyncio,json,subprocess,os,tempfile,sys
from playwright.async_api import async_playwright
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE='file://'+os.path.join(ROOT,'src','artifact.html')
RU='АБВГДЕЖЗИКЛМНОПРСТУФХЦЧШ'
fails=[]
def check(c,msg):
    print(('ok   ' if c else 'FAIL ')+msg)
    if not c: fails.append(msg)
def faces(fc):
    d=tempfile.mkdtemp();subprocess.run([sys.executable,os.path.join(ROOT,'tests','faces.py'),json.dumps(fc),d],check=True);return d
async def scan(pg,d):
    for F in 'UFRBLD':
        await pg.set_input_files('#scan-file',f'{d}/face_{F}.jpg');await pg.wait_for_timeout(200);await pg.click('#scan-shot');await pg.wait_for_timeout(100)
        if await pg.query_selector('[data-sk="keep"]'): await pg.click('[data-sk="keep"]')
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg=await b.new_page(viewport={'width':390,'height':844})
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:200]))
        await pg.goto(PAGE);await pg.wait_for_timeout(400)
        check(not await pg.evaluate("document.getElementById('intro').hidden"),'first launch shows the tour');await pg.click('#intro-skip')
        check(await pg.evaluate("document.querySelector('#v-prog').classList.contains('on')"),'opens on Сегодня')
        # every scheme mode
        await pg.click('#tabs [data-t="scheme"]')
        for v in ['f','r','p','k']:
            await pg.click(f'#sc-dir [data-v="{v}"]')
            for t in ['c','e','all']:
                await pg.click(f'#sc-type [data-v="{t}"]');await pg.click('#sc-view [data-v="3d"]');await pg.click('#sc-view [data-v="net"]')
        await pg.click('#sc-dir [data-v="f"]');await pg.click('#sc-kb [data-k="2"]');await pg.wait_for_timeout(1400)
        # images
        await pg.click('#sc-sect [data-v="img"]');await pg.click('#im-a .chip');await pg.click('[data-im="save"]')
        await pg.click('#im-mode [data-v="base"]');check('Образов: 1' in await pg.inner_text('#im-stat'),'image saved')
        await pg.click('#sc-sect [data-v="letters"]')
        # today counts the answer
        await pg.click('#tabs [data-t="prog"]');check('1 из 20' in await pg.inner_text('#td-plan') and 'Цвета → буква' in await pg.inner_text('#td-plan'),'today plan counts answers, colours first');check('подряд' in await pg.inner_text('#td-streak'),'streak card shown')
        # trace, formulas, progress modes
        await pg.click('#tabs [data-t="trace"]');await pg.click('#tr-view [data-v="3d"]');await pg.click('#tr-check')
        await pg.click('#tabs [data-t="alg"]');await pg.click('#al-grid [data-si="2"]');await pg.wait_for_timeout(300)
        await pg.click('#tabs [data-t="prog"]')
        for m in ['','r','p','k']: await pg.click(f'#pg-mode [data-v="{m}"]')
        # scan from trace -> both tabs get the cube
        await pg.click('#tabs [data-t="solve"]');scr=await pg.inner_text('#so-scr')
        fc=json.loads(subprocess.run(['node',os.path.join(ROOT,'tests','mkstate.js'),scr,'ok','0'],capture_output=True,text=True).stdout)['fc']
        await pg.click('#tabs [data-t="trace"]');await pg.click('#tr-scan');await scan(pg,faces(fc))
        check('распознан' in await pg.inner_text('#scan-status'),'scan recognised')
        await pg.click('#scan-use');await pg.wait_for_timeout(200)
        check(await pg.evaluate("document.querySelector('#v-trace').classList.contains('on')") and await pg.inner_text('#tr-scr')=='Отсканированный кубик','scan loaded into trace')
        await pg.click('#tabs [data-t="solve"]');check('Отсканированный' in await pg.inner_text('#so-scr'),'same scan loaded into solve')
        check(not await pg.evaluate("document.querySelector('#so-3dbox').hidden"),'3D cube shown for scanned cube')
        # mistake finder: several mistakes on a generated scramble
        await pg.click('#so-new')
        for kind,expect in [('ok','Ошибок нет'),('noundo','забыта отмена'),("skip","пропущен"),("twice","два раза")]:
            scr=await pg.inner_text('#so-scr')
            info=json.loads(subprocess.run(['node',os.path.join(ROOT,'tests','mkstate.js'),scr,'ok','0'],capture_output=True,text=True).stdout)
            k=next(i+1 for i,h in enumerate(info['hasSetup']) if h and i>=2)
            st=json.loads(subprocess.run(['node',os.path.join(ROOT,'tests','mkstate.js'),scr,kind,str(k)],capture_output=True,text=True).stdout)['fc']
            await pg.click('#so-pad');await pg.click('#so-pad');await pg.click('#so-pad')
            await pg.click('#so-diagbtn');await scan(pg,faces(st));await pg.click('#scan-use');await pg.wait_for_timeout(200)
            txt=await pg.inner_text("#so-diag");check(expect in txt,f"mistake finder: {kind} -> \"{expect}\"");print(txt[:400])
            await pg.click('#so-cancel')
        # execution drill: a series, answer, stats on today
        await pg.click('#tabs [data-t="alg"]');await pg.click('#al-sect [data-v="ex"]');await pg.click('#ex-len [data-v="6"]')
        for i in range(7):
            await pg.click('#ex-pad');await pg.wait_for_timeout(40)
        await pg.click('[data-ex="ok"]')
        check(await pg.evaluate("JSON.parse(localStorage.getItem('bld-trainer-v1')).ex.n")==1,'execution series saved')
        await pg.click('#tabs [data-t="prog"]');await pg.wait_for_timeout(150)
        check(not await pg.evaluate("document.getElementById('pg-exw').hidden"),'execution stats shown')
        await pg.click('#tabs [data-t="trace"]');await pg.wait_for_timeout(150)
        bx=await pg.evaluate("(()=>{const r=document.getElementById('tr-check').getBoundingClientRect();return r.bottom})()")
        check(bx<=844-58+1,'trace check button visible above tab bar')
        # path viewer after a trace check
        await pg.click('#tabs [data-t="trace"]');await pg.click('#tr-new');await pg.click('#tr-check');await pg.click('#tr-path')
        check('Память пустая' in await pg.inner_text('.pvcap'),'path viewer explains an empty memo')
        await pg.click('#pv-src [data-v="ref"]');await pg.click('[data-pv="fwd"]')
        check('Шаг 1' in await pg.inner_text('.pvcap'),'path viewer shows the first step')
        await pg.click('[data-pv="end"]')
        check('на местах' in await pg.inner_text('.pvcap'),'reference path ends with everything solved')
        await pg.click('#pv-v [data-v="3d"]');await pg.wait_for_timeout(150)
        check(await pg.evaluate("document.querySelectorAll('#pv-ov > path').length")>3,'path arrows drawn on the 3D cube')
        # find the break drill
        await pg.click('#tabs [data-t="trace"]');await pg.click('#tr-view [data-v="net"]');await pg.click('#tr-sect [data-v="brk"]');await pg.wait_for_timeout(150)
        check('Память до разрыва' in await pg.inner_text('#bk-memo'),'find-the-break question shown')
        good=await pg.evaluate("(()=>{for(let i=0;i<54;i++){const r=document.querySelector('#bk-net rect[data-loc=\"'+i+'\"]');if(r&&r.getAttribute('opacity')==='1'&&i%9!==4){const b=r.getBoundingClientRect();return [b.left+b.width/2,b.top+b.height/2];}}})()")
        await pg.mouse.click(good[0],good[1]);await pg.wait_for_timeout(100)
        check(await pg.inner_text('#bk-res')!='','find-the-break answer checked')
        await pg.click('#tr-sect [data-v="trace"]')
        # help, lesson, guided solve
        await pg.click('#tabs [data-t="trace"]');await pg.click('#help-btn')
        check('Трассировка' in await pg.inner_text('#help-body'),'help opens the chapter of the current screen')
        await pg.click('#help-x')
        await pg.click('#tabs [data-t="prog"]');await pg.click('[data-lsn]');n=0
        while await pg.inner_text('#ls-next')!='Готово' and n<10: await pg.click('#ls-next');n+=1
        await pg.click('#ls-next');check('пройден' in await pg.inner_text('#td-stage'),'stage lesson completes')
        ok_all=await pg.evaluate("(()=>{const B=window.__bld;for(let i=0;i<100;i++){B.gdNew();if(!B.gdState(B.gd.steps.length).every((v,j)=>v===j))return false;}return true;})()")
        check(ok_all,'100 guided solves end solved')
        await pg.click('#tabs [data-t="solve"]');await pg.click('#so-sect [data-v="gd"]');await pg.click('[data-gd="start"]')
        check('Шаг 1' in await pg.inner_text('#gd-top'),'guided solve shows the first step')
        await pg.click('#so-sect [data-v="blind"]')
        # whole-method demonstration (short example, skipped through)
        await pg.click('#tabs [data-t="solve"]');await pg.click('#so-sect [data-v="gd"]')
        for _ in range(40):
            if await pg.query_selector('[data-gd="demo1"]'): break
            await pg.click('[data-gd="back"]')
        await pg.click('[data-gd="demo1"]');await pg.click('[data-sp="4"]')
        for _ in range(400):
            if await pg.query_selector('[data-dm="again"]'): break
            try: await pg.click('[data-dm="fwd"]',timeout=300)
            except Exception: pass
            await pg.wait_for_timeout(80)
        check(await pg.query_selector('[data-dm="again"]') is not None and await pg.evaluate("window.__bld.gdc.st.every((v,i)=>v===i)"),'demonstration ends with a solved cube')
        await pg.click('[data-dm="stop"]')
        check(not errs,'no JS errors '+str(errs))
        await b.close()
asyncio.run(main())
print('FAILED' if fails else 'ALL OK',len(fails))
sys.exit(1 if fails else 0)
