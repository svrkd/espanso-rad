const {chromium}=require('playwright');const fs=require('fs');
const casos=JSON.parse(fs.readFileSync(process.argv[2]));const out=process.argv[3];
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1300,height:2000}});
await p.goto('https://calc.fetalmedicinebarcelona.org/doppler',{timeout:60000,waitUntil:'networkidle'});
const res=[];
for(const c of casos){
  const ins=await p.$$('input');
  for(const i of [2,3,4,5,8,9,10]) await ins[i].fill('');
  await ins[0].fill(String(c.s));await ins[1].fill(String(c.d));
  const v=String(c.valor);
  const idx={ip_au:2,ip_acm:3,pvs_acm:4,rcp:5,ip_ut:8}[c.medida];
  await ins[idx].fill(v);await p.keyboard.press('Tab');
  await p.waitForTimeout(900);
  const t=(await p.innerText('main')).replace(/\n/g,' ');
  const sec={ip_au:/Umbilical artery Percentile:\s*([^ ]+)/,ip_acm:/Middle cerebral artery Percentile:\s*([^ ]+)/,
    pvs_acm:/MoMs:\s*([^ ]+(?: \. [^ ]+)?)/,rcp:/Cerebroplacental ratio CPR:.*?Percentile:\s*([^ ]+)/,ip_ut:/Average PI:.*?Percentile:\s*([^ ]+)/}[c.medida];
  const m=t.match(sec); c.site={v:m?m[1]:null};
  if(c.medida=='pvs_acm'){const r=t.match(/MoMs:\s*(.*?)\s*Result:\s*(\S+)/);c.site.v=r?r[1].replace(/ /g,''):null;c.site.res=r?r[2]:null;}
  res.push(c);
  if(res.length%25==0){fs.writeFileSync(out,JSON.stringify(res));console.log(res.length);}
  await p.waitForTimeout(600);
}
fs.writeFileSync(out,JSON.stringify(res));await b.close();})();
