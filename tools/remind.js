// Sends the daily reminder. Secret PUSH_CONFIG: one JSON per line {sub,pub,priv}, made on the device (Settings → Напоминания).
// s/reminder.json (settings branch) is written by the app: hour, on, pause (no reminders before this date), last (day already counted).
const fs=require('fs'),webpush=require('web-push');
const F='s/reminder.json',cfg=Object.assign({hour:19,on:true,pause:'',last:'',sent:''},JSON.parse(fs.readFileSync(F,'utf8')));
const now=new Date(),tz={timeZone:'Europe/Berlin'};
const today=now.toLocaleDateString('sv-SE',tz),hour=+now.toLocaleString('en-GB',{...tz,hour:'numeric',hourCycle:'h23'});
const force=process.env.EVENT==='workflow_dispatch';
const why=!cfg.on?'reminders off':cfg.pause&&today<cfg.pause?'paused until '+cfg.pause:cfg.last===today?'already trained today':cfg.sent===today?'already sent today':
  hour<cfg.hour?'before '+cfg.hour+':00':hour>cfg.hour+3?'too late today':'';
if(why&&!force){console.log('skip: '+why+' (Berlin '+today+' '+hour+':xx)');process.exit(0);}
const subs=(process.env.PUSH_CONFIG||'').split('\n').map(s=>s.trim()).filter(Boolean);
if(!subs.length){console.log('no PUSH_CONFIG secret yet');process.exit(0);}
(async()=>{let bad=0;for(const line of subs){try{const c=JSON.parse(line);
    await webpush.sendNotification(c.sub,'daily',{TTL:6*3600,urgency:'normal',vapidDetails:{subject:'https://jokessik.github.io/bld-trainer/',publicKey:c.pub,privateKey:c.priv}});console.log('sent');}
  catch(e){bad++;console.log('failed',e.statusCode||'',e.body||e.message);}}
  if(bad===subs.length)process.exit(1);
  if(!force){cfg.sent=today;fs.writeFileSync(F,JSON.stringify(cfg,null,2)+'\n');}})();
