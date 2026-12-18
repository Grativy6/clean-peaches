const {chromium}=require("playwright"),assert=require("node:assert/strict"),path=require("node:path");
const {pathToFileURL}=require('node:url');
(async()=>{
 const b=await chromium.launch({channel:"chrome",headless:true});
 try{
  const p=await b.newPage({offline:true});
  const errors=[];
  p.on('pageerror',e=>errors.push(String(e)));
  p.on('request',r=>{if(!r.url().startsWith('file:'))errors.push(r.url())});
  await p.goto(pathToFileURL(path.join(__dirname,'which-question.html')).href);
  const val=id=>p.locator('#'+id).textContent();
  for(const width of [1140,885,621,390,320]){
   await p.setViewportSize({width,height:870});
   assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
   if(process.env.SNAPSHOT==='1'&&[1140,390].includes(width))await p.screenshot({path:path.join(__dirname,'test-'+width+'.png'),fullPage:true});
  }
  const states=[['000','111','111','111'],['100','100','111','111'],['110','110','110','111']];
  let checks=0;
  for(let t=0;t<3;t++){
   await p.locator('[data-n="'+t+'"]').click();
   const raw=await val('packet');
   for(let n=0;n<4;n++){
     await p.locator('[data-b="'+n+'"]').click();
     assert.equal(raw,await val('packet'));
     const values=[await val('g'),await val('m'),await val('b')];
     assert.equal(values.map(x=>['Settled','Dust','Porch'].includes(x)?1:0).join(''),states[t][n]);
     for(let cut=20;cut<=26;cut++){
        await p.locator('#limit').evaluate((el,v)=>{el.value=v;el.dispatchEvent(new Event('input'))},String(cut));
        const outcome=t===0&&n===0&&[22,23].includes(cut)?'Unresolved':cut>=24?'Condition passes':'Condition fails';
        assert.equal(await val('decision'),outcome);checks++;
     }
   }
  }
  assert.deepEqual(errors,[]);console.log('Offline browser passed at five widths. Tested 12 case/tag combinations, '+checks+' decisions and unchanged input records.');
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
