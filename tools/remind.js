// Sends the daily reminder. Secrets: VAPID_PRIVATE, PUSH_SUBS (one subscription JSON per line).
const webpush=require('web-push');
const PUB='BHZvAPwWfhAF_a0dVxz9ANVZQigoKifc8HRB0x3DjG1fyLrfUF_KeYZIbd1IV7MMB2xcw08WD3YM9GYUv5g8Fmc';
webpush.setVapidDetails('https://jokessik.github.io/bld-trainer/',PUB,process.env.VAPID_PRIVATE);
// cron runs at 17:00 and 18:00 UTC; send only the run that is 19:00 in Berlin (handles summer time)
const sched=process.env.SCHED||'';
if(sched){const now=new Date(),bh=+new Intl.DateTimeFormat('en-GB',{timeZone:'Europe/Berlin',hour:'numeric',hourCycle:'h23'}).format(now);
  const off=(bh-now.getUTCHours()+24)%24,utc=+sched.split(' ')[1];
  if((utc+off)%24!==19){console.log('skip: '+sched+' is not 19:00 in Berlin (UTC+'+off+')');process.exit(0);}}
const subs=(process.env.PUSH_SUBS||'').split('\n').map(s=>s.trim()).filter(Boolean);
if(!subs.length){console.log('no PUSH_SUBS secret yet');process.exit(0);}
(async()=>{let bad=0;for(const s of subs){try{await webpush.sendNotification(JSON.parse(s),'daily',{TTL:6*3600,urgency:'normal'});console.log('sent');}
  catch(e){bad++;console.log('failed',e.statusCode,e.body||e.message);}}
  if(bad===subs.length)process.exit(1);})();
