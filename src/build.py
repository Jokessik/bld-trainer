"""Собирает обе версии приложения из исходников в src/.

  python3 src/build.py

artifact.html  версия для артефакта Claude (синхронизация через db)
index.html, sw.js, manifest.webmanifest  офлайн-версия для GitHub Pages
"""
import os,hashlib,subprocess,sys
_t=subprocess.run(['node',os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'tests','cube.test.js')],capture_output=True,text=True,env={**os.environ,'N':os.environ.get('N','1000')})
print(_t.stdout.strip() or _t.stderr.strip()[-800:])
if _t.returncode!=0:
    sys.exit('Тесты не прошли, сборка остановлена')
R=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(R)
src=open(os.path.join(R,'index.src.html'),encoding='utf-8').read()
import datetime
VER=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M UTC')
full=src.replace('/*CUBE*/',open(os.path.join(R,'cube.js'),encoding='utf-8').read()).replace('__VER__',VER)
open(os.path.join(R,'artifact.html'),'w',encoding='utf-8').write(full)
U={'cyrillic':'U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116','latin':'U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD'}
fonts=''.join(f"@font-face{{font-family:Rubik;font-style:normal;font-display:swap;font-weight:{w};src:url(./fonts/rubik-{s}-{w}-normal.woff2) format('woff2');unicode-range:{r}}}\n" for w in (400,500,600,700) for s,r in U.items())
old='<link rel="preconnect" href="https://fonts.googleapis.com">\n<link href="https://fonts.googleapis.com/css2?family=Rubik:wght@400;500;600;700&display=swap" rel="stylesheet">'
assert old in full
head=('<link rel="manifest" href="./manifest.webmanifest">\n<meta name="theme-color" content="#111318">\n<meta name="apple-mobile-web-app-capable" content="yes">\n'
 '<meta name="mobile-web-app-capable" content="yes">\n<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">\n'
 '<meta name="apple-mobile-web-app-title" content="Слепая сборка">\n<link rel="apple-touch-icon" href="./icon-180.png">\n<style>\n'+fonts+'</style>')
off=full.replace(old,head).replace('<p>Тренажёр Old Pochmann</p>','<p>Офлайн-версия</p>')
REG=("<script>if('serviceWorker' in navigator){const had=!!navigator.serviceWorker.controller;let done=false;"
 "navigator.serviceWorker.addEventListener('controllerchange',()=>{if(had&&!done){done=true;location.reload();}});"
 "window.addEventListener('load',()=>navigator.serviceWorker.register('./sw.js',{updateViaCache:'none'}).then(r=>{r.update();"
 "document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible')r.update();});}).catch(()=>{}));}</script>")
off=off.replace('</body>',REG+'\n</body>')
open(os.path.join(ROOT,'index.html'),'w',encoding='utf-8').write(off)
files=['./','./index.html','./manifest.webmanifest','./icon-180.png','./icon-192.png','./icon-512.png']+['./fonts/'+f for f in sorted(os.listdir(os.path.join(ROOT,'fonts')))]
h=hashlib.sha1(off.encode()).hexdigest()[:10]
lst=', '.join('"'+f+'"' for f in files)
open(os.path.join(ROOT,'sw.js'),'w').write(f'''const CACHE='bld-{h}';
const FILES=[{lst}];
self.addEventListener('install',e=>{{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(FILES.map(f=>new Request(f,{{cache:'reload'}})))).then(()=>self.skipWaiting()));}});
self.addEventListener('activate',e=>{{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE&&k!=='bld-meta').map(k=>caches.delete(k)))).then(()=>self.clients.claim()));}});
const fromNet=(r,key,c)=>fetch(r,{{cache:'no-store'}}).then(res=>{{if(res.ok)c.put(key,res.clone());return res;}});
self.addEventListener('fetch',e=>{{const r=e.request;if(r.method!=='GET'||new URL(r.url).origin!==location.origin)return;
  const nav=r.mode==='navigate'||new URL(r.url).pathname.endsWith('/index.html');const key=nav?'./index.html':r;
  e.respondWith(caches.open(CACHE).then(c=>c.match(key,{{ignoreSearch:true}}).then(hit=>{{
    if(nav){{const net=fromNet(r,key,c);const slow=new Promise(ok=>setTimeout(()=>ok(hit),2500));
      return Promise.race([net.catch(()=>hit),hit?slow:net]).then(x=>x||net);}}
    return hit||fromNet(r,key,c);}})));}});
''')
PUSH=r"""const dk=(t=new Date())=>t.getFullYear()+'-'+String(t.getMonth()+1).padStart(2,'0')+'-'+String(t.getDate()).padStart(2,'0');
const plural=(n,f)=>f[(n%10===1&&n%100!==11)?0:(n%10>=2&&n%10<=4&&(n%100<10||n%100>=20))?1:2];
self.addEventListener('push',e=>{e.waitUntil(caches.open('bld-meta').then(c=>c.match('./meta')).then(r=>r?r.json():{}).catch(()=>({})).then(m=>{
  const t=dk(),d=new Date();d.setDate(d.getDate()-1);const y=dk(d),done=m.today===t,n=m.day===t||m.day===y?(m.n||0):0,w=plural(n,['день','дня','дней']);
  const body=done?`Сегодня уже засчитано. Серия: ${n} ${w}`:n?`Серия ${n} ${w}. Один блок из плана, и день засчитан`:'Пара минут букв или одна трассировка, и день засчитан';
  return self.registration.showNotification(done?'Слепая сборка':'Пора потренироваться',{body,icon:'./icon-192.png',badge:'./icon-192.png',tag:'daily'});}));});
self.addEventListener('notificationclick',e=>{e.notification.close();e.waitUntil(clients.matchAll({type:'window',includeUncontrolled:true}).then(ws=>{for(const w of ws)if('focus' in w)return w.focus();return clients.openWindow('./');}));});
"""
open(os.path.join(ROOT,'sw.js'),'a').write(PUSH)
print('built, cache',h)
