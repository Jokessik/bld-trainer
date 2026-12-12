// Sends the daily reminder. Secret PUSH_CONFIG: one JSON per line {sub,pub,priv}, made on the device by Settings → Напоминания.
const webpush=require('web-push');
// cron runs at 17:00 and 18:00 UTC; send only the run that is 19:00 in Berlin (handles summer time)
const sched=process.env.SCHED||'';
if(sched){const now=new Date(),bh=+new Intl.DateTimeFormat('en-GB',{timeZone:'Europe/Berlin',hour:'numeric',hourCycle:'h23'}).format(now);
  const off=(bh-now.getUTCHours()+24)%24,utc=+sched.split(' ')[1];
  if((utc+off)%24!==19){console.log('skip: '+sched+' is not 19:00 in Berlin (UTC+'+off+')');process.exit(0);}}
const cfg=(process.env.PUSH_CONFIG||'').split('\n').map(s=>s.trim()).filter(Boolean);
if(!cfg.length){console.log('no PUSH_CONFIG secret yet');process.exit(0);}
(async()=>{let bad=0;for(const line of cfg){try{const c=JSON.parse(line);
    await webpush.sendNotification(c.sub,'daily',{TTL:6*3600,urgency:'normal',vapidDetails:{subject:'https://jokessik.github.io/bld-trainer/',publicKey:c.pub,privateKey:c.priv}});console.log('sent');}
  catch(e){bad++;console.log('failed',e.statusCode||'',e.body||e.message);}}
  if(bad===cfg.length)process.exit(1);})();
