const {chromium}=require('playwright');const fs=require('fs');
const casos=JSON.parse(fs.readFileSync(process.argv[2]));const out=process.argv[3];
const URL='https://www.fetalmed.net/calculadoras/biometria-fetal/';
const btn={hadlock1984:'#bhad84',snijders1994:'#bsn94',intergrowth2014:'#big21',hadlock1991:'#bhad84'};
const IDS=['#rBC','#rBZ','#rHC','#rHZ','#rAC','#rAZ','#rFC','#rFZ','#rEP','#rEZ','#rEV'];
(async()=>{const b=await chromium.launch();let p;let cur=null;
async function abrir(){if(p)await p.close();p=await b.newPage({viewport:{width:1280,height:2400}});
  await p.goto(URL,{timeout:60000,waitUntil:'domcontentloaded'});await p.waitForTimeout(3000);
  await p.click('#ehad91');await p.selectOption('#fmla','bpdhcacfl');cur=null;}
await abrir();const res=[];let reab=0;
for(const c of casos){
  let ok=false;
  for(let t=0;t<3&&!ok;t++){
    if(cur!==c.curva){await p.click(btn[c.curva]);cur=c.curva;await p.waitForTimeout(500);}
    await p.evaluate(ids=>ids.forEach(i=>{const e=document.querySelector(i);if(e)e.textContent='';}),IDS);
    for(const [id,v] of [['#gaW',c.s],['#gaD',c.d],['#bpdI',c.mm.dbp],['#hcI',c.mm.cc],['#acI',c.mm.ca],['#flI',c.mm.cf]]){
      await p.fill(id,'');await p.type(id,String(v));}
    for(let k=0;k<10;k++){await p.waitForTimeout(300);
      const v=await p.evaluate(ids=>ids.map(i=>document.querySelector(i).textContent.trim()),IDS);
      if(v.every(x=>x!=='')){c.site={dbp:[v[0],v[1]],cc:[v[2],v[3]],ca:[v[4],v[5]],cf:[v[6],v[7]],peso:[v[8],v[9],v[10]]};
        c.eco=await p.evaluate(()=>['#gaW','#gaD','#bpdI','#hcI','#acI','#flI'].map(i=>document.querySelector(i).value));ok=true;break;}}
    if(!ok){reab++;await abrir();}
  }
  if(!ok)c.site=null;
  res.push(c);
  if(res.length%50==0){fs.writeFileSync(out,JSON.stringify(res));console.log(res.length,'reaberturas',reab);}
  await p.waitForTimeout(600);
}
fs.writeFileSync(out,JSON.stringify(res));console.log('fim',res.length,'reaberturas',reab);await b.close();})();
