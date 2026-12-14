const CACHE='bld-c8a2b619b7';
const FILES=["./", "./index.html", "./manifest.webmanifest", "./icon-180.png", "./icon-192.png", "./icon-512.png", "./fonts/rubik-cyrillic-400-normal.woff2", "./fonts/rubik-cyrillic-500-normal.woff2", "./fonts/rubik-cyrillic-600-normal.woff2", "./fonts/rubik-cyrillic-700-normal.woff2", "./fonts/rubik-latin-400-normal.woff2", "./fonts/rubik-latin-500-normal.woff2", "./fonts/rubik-latin-600-normal.woff2", "./fonts/rubik-latin-700-normal.woff2"];
self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(FILES.map(f=>new Request(f,{cache:'reload'})))).then(()=>self.skipWaiting()));});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE&&k!=='bld-meta').map(k=>caches.delete(k)))).then(()=>self.clients.claim()));});
const fromNet=(r,key,c)=>fetch(r,{cache:'no-store'}).then(res=>{if(res.ok)c.put(key,res.clone());return res;});
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET'||new URL(r.url).origin!==location.origin)return;
  const nav=r.mode==='navigate'||new URL(r.url).pathname.endsWith('/index.html');const key=nav?'./index.html':r;
  e.respondWith(caches.open(CACHE).then(c=>c.match(key,{ignoreSearch:true}).then(hit=>{
    if(nav){const net=fromNet(r,key,c);const slow=new Promise(ok=>setTimeout(()=>ok(hit),2500));
      return Promise.race([net.catch(()=>hit),hit?slow:net]).then(x=>x||net);}
    return hit||fromNet(r,key,c);})));});
const dk=(t=new Date())=>t.getFullYear()+'-'+String(t.getMonth()+1).padStart(2,'0')+'-'+String(t.getDate()).padStart(2,'0');
const plural=(n,f)=>f[(n%10===1&&n%100!==11)?0:(n%10>=2&&n%10<=4&&(n%100<10||n%100>=20))?1:2];
self.addEventListener('push',e=>{e.waitUntil(caches.open('bld-meta').then(c=>c.match('./meta')).then(r=>r?r.json():{}).catch(()=>({})).then(m=>{
  const t=dk(),d=new Date();d.setDate(d.getDate()-1);const y=dk(d),done=m.today===t,n=m.day===t||m.day===y?(m.n||0):0,w=plural(n,['день','дня','дней']);
  const body=done?`Сегодня уже засчитано. Серия: ${n} ${w}`:n?`Серия ${n} ${w}. Один блок из плана, и день засчитан`:'Пара минут букв или одна трассировка, и день засчитан';
  return self.registration.showNotification(done?'Слепая сборка':'Пора потренироваться',{body,icon:'./icon-192.png',badge:'./icon-192.png',tag:'daily'});}));});
self.addEventListener('notificationclick',e=>{e.notification.close();e.waitUntil(clients.matchAll({type:'window',includeUncontrolled:true}).then(ws=>{for(const w of ws)if('focus' in w)return w.focus();return clients.openWindow('./');}));});
