const {chromium}=require('playwright');const fs=require('fs');
const casos=JSON.parse(fs.readFileSync(process.argv[2]));const out=process.argv[3];
(async()=>{const b=await chromium.launch();const p=await b.newPage();
await p.goto('https://www.fetalmed.net/calculadoras/calculadora-barcelona-doppler/',{timeout:60000,waitUntil:'domcontentloaded'});
await p.waitForTimeout(3000);const res=[];
for(const c of casos){
  for(const f of ['#bcn-ua-pi','#bcn-mca-pi','#bcn-uta-right','#bcn-uta-left']) await p.fill(f,'');
  await p.fill('#bcn-ga-weeks',String(c.s));await p.fill('#bcn-ga-days',String(c.d));
  const v=String(c.valor);
  if(c.medida=='ip_au') await p.fill('#bcn-ua-pi',v);
  if(c.medida=='ip_acm') await p.fill('#bcn-mca-pi',v);
  if(c.medida=='rcp'){await p.fill('#bcn-ua-pi',String(c.au));await p.fill('#bcn-mca-pi',String(c.acm));}
  if(c.medida=='ip_ut'){await p.fill('#bcn-uta-right',v);await p.fill('#bcn-uta-left',v);}
  await p.waitForTimeout(900);
  const g=async id=>(await p.innerText(id)).trim();
  const id={ip_au:'#bcn-ua-badge',ip_acm:'#bcn-mca-badge',rcp:'#bcn-cpr-badge',ip_ut:'#bcn-uta-badge'}[c.medida];
  c.site={v:await g(id)}; if(c.medida=='rcp') c.site.rcpv=await g('#bcn-cpr-value');
  res.push(c);
  if(res.length%25==0){fs.writeFileSync(out,JSON.stringify(res));console.log(res.length);}
  await p.waitForTimeout(600);
}
fs.writeFileSync(out,JSON.stringify(res));await b.close();})();
