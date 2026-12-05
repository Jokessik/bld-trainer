"""Собирает обе версии приложения из исходников в src/.

  python3 src/build.py

artifact.html  версия для артефакта Claude (синхронизация через db)
index.html, sw.js, manifest.webmanifest  офлайн-версия для GitHub Pages
"""
import os,hashlib
R=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(R)
src=open(os.path.join(R,'index.src.html'),encoding='utf-8').read()
full=src.replace('/*CUBE*/',open(os.path.join(R,'cube.js'),encoding='utf-8').read())
open(os.path.join(R,'artifact.html'),'w',encoding='utf-8').write(full)
U={'cyrillic':'U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116','latin':'U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD'}
fonts=''.join(f"@font-face{{font-family:Rubik;font-style:normal;font-display:swap;font-weight:{w};src:url(./fonts/rubik-{s}-{w}-normal.woff2) format('woff2');unicode-range:{r}}}\n" for w in (400,500,600,700) for s,r in U.items())
old='<link rel="preconnect" href="https://fonts.googleapis.com">\n<link href="https://fonts.googleapis.com/css2?family=Rubik:wght@400;500;600;700&display=swap" rel="stylesheet">'
assert old in full
head=('<link rel="manifest" href="./manifest.webmanifest">\n<meta name="theme-color" content="#111318">\n<meta name="apple-mobile-web-app-capable" content="yes">\n'
 '<meta name="mobile-web-app-capable" content="yes">\n<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">\n'
 '<meta name="apple-mobile-web-app-title" content="Слепая сборка">\n<link rel="apple-touch-icon" href="./icon-180.png">\n<style>\n'+fonts+'</style>')
off=full.replace(old,head).replace('<p>Тренажёр Old Pochmann</p>','<p>Офлайн-версия</p>')
off=off.replace('</body>',"<script>if('serviceWorker' in navigator)window.addEventListener('load',()=>navigator.serviceWorker.register('./sw.js').catch(()=>{}));</script>\n</body>")
open(os.path.join(ROOT,'index.html'),'w',encoding='utf-8').write(off)
files=['./','./index.html','./manifest.webmanifest','./icon-180.png','./icon-192.png','./icon-512.png']+['./fonts/'+f for f in sorted(os.listdir(os.path.join(ROOT,'fonts')))]
h=hashlib.sha1(off.encode()).hexdigest()[:10]
lst=', '.join('"'+f+'"' for f in files)
open(os.path.join(ROOT,'sw.js'),'w').write(f'''const CACHE='bld-{h}';
const FILES=[{lst}];
self.addEventListener('install',e=>{{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(FILES)).then(()=>self.skipWaiting()));}});
self.addEventListener('activate',e=>{{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()));}});
self.addEventListener('fetch',e=>{{const r=e.request;if(r.method!=='GET'||new URL(r.url).origin!==location.origin)return;
  const key=r.mode==='navigate'?'./index.html':r;
  e.respondWith(caches.open(CACHE).then(c=>c.match(key,{{ignoreSearch:true}}).then(hit=>{{
    const net=fetch(r).then(res=>{{if(res.ok)c.put(key,res.clone());return res;}}).catch(()=>hit);
    return hit||net;}})));}});
''')
print('built, cache',h)
