const CACHE='bld-27b145c877';
const FILES=["./", "./index.html", "./manifest.webmanifest", "./icon-180.png", "./icon-192.png", "./icon-512.png", "./fonts/rubik-cyrillic-400-normal.woff2", "./fonts/rubik-cyrillic-500-normal.woff2", "./fonts/rubik-cyrillic-600-normal.woff2", "./fonts/rubik-cyrillic-700-normal.woff2", "./fonts/rubik-latin-400-normal.woff2", "./fonts/rubik-latin-500-normal.woff2", "./fonts/rubik-latin-600-normal.woff2", "./fonts/rubik-latin-700-normal.woff2"];
self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(FILES.map(f=>new Request(f,{cache:'reload'})))).then(()=>self.skipWaiting()));});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()));});
const fromNet=(r,key,c)=>fetch(r,{cache:'no-store'}).then(res=>{if(res.ok)c.put(key,res.clone());return res;});
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET'||new URL(r.url).origin!==location.origin)return;
  const nav=r.mode==='navigate'||new URL(r.url).pathname.endsWith('/index.html');const key=nav?'./index.html':r;
  e.respondWith(caches.open(CACHE).then(c=>c.match(key,{ignoreSearch:true}).then(hit=>{
    if(nav){const net=fromNet(r,key,c);const slow=new Promise(ok=>setTimeout(()=>ok(hit),2500));
      return Promise.race([net.catch(()=>hit),hit?slow:net]).then(x=>x||net);}
    return hit||fromNet(r,key,c);})));});
