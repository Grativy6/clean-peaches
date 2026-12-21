'use strict'
const {chromium}=require('playwright'),fs=require('node:fs'),assert=require('node:assert/strict'),path=require('node:path')
const {pathToFileURL}=require('node:url')
const src=path.resolve(__dirname,'../../work/claim-window-tolerance')
const {engine:E,api}=require(src+'/reader.cjs')
const url=pathToFileURL(path.resolve(__dirname,'../../index.html')).href
const hash=v=>require('node:crypto').createHash('sha256').update(v).digest('hex')
const buf=(raw,name='case.json')=>({name,mimeType:'application/octet-stream',buffer:Buffer.from(raw)})
;(async()=>{
 const b=await chromium.launch({channel:'chrome',headless:true})
 try{
 let p;const errors=[]
 const id=k=>'#tl'+k,click=k=>p.click(id(k)),fill=(k,v)=>p.fill(id(k),v),text=k=>p.textContent(id(k))
 const shows=k=>p.waitForSelector(id(k)+':visible'),gone=k=>p.waitForSelector(id(k),{state:'hidden'})
 const fit=async()=>assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true)
 const choose=m=>p.click('[data-assume='+m+']')
 const report=async(status)=>{
    await shows('Report');await gone('Error')
    const r=JSON.parse(await text('Exact'));assert.equal(r.status,status)
    assert.equal(await p.getAttribute(id('Report'),'data-status'),status)
    await fit()
    return r
 }
 const pick=async(key,status)=>{await p.click('[data-band='+key+']');return report(status)}
 const save=async k=>{
   const [d]=await Promise.all([p.waitForEvent('download'),click(k)])
   return fs.readFileSync(await d.path(),'utf-8')
 }
 const open=async(width=1280)=>{
   if(p)await p.context().close()
   p=await b.newPage({offline:true,acceptDownloads:true,viewport:{width,height:840}})
   p.setDefaultTimeout(5500)
   p.on('pageerror',e=>errors.push(String(e)))
   p.on('request',r=>{if(!/^(blob|file):/.test(r.url()))errors.push('Network')})
   await p.goto(url);await p.click('[data-tab=tolerance]');await shows('Ask');await fit()
   assert(await p.isDisabled(id('Freeze')))
   assert.equal(await p.locator('[data-assume][aria-pressed=true]').count(),0)
 }
 const pin=async(k,stamp)=>{
   await p.setInputFiles(id(k+'Stamp'),buf(stamp,'fingerprint.txt'))
   await p.waitForFunction(([k,s])=>document.getElementById(k).value===s,['tl'+k+'ID',stamp])
 }
 const restore=async(raw,stamp)=>{
    await click('Load');await shows('Open')
    await p.setInputFiles(id('Source'),buf(raw));await pin('Source',stamp)
    await click('Restore');await shows('Locked')
 }
 const freeze=async(model)=>{await choose(model);await click('Freeze');await shows('Locked')}
 const accept=()=>p.once('dialog',d=>d.accept())
 await open()
 await choose('plane');await fill('Delta','-1');await click('Freeze');await shows('Error')
 await fill('Delta','0.04');await fill('Purpose','Measure this landing.\nNo other promises.')
 await click('Freeze');await shows('Locked')
 const req=await save('Request'),stamp=(await save('Pin')).trim()
 const held=await E.reopen(req,stamp)
 let r=await pick('one','mixed')
 assert.equal(r.price,'1/20');assert.match(await text('Cost'),/0\.016 m/)
 assert.equal(await p.locator('#tlWitnesses section').count(),2)
 assert.equal((await pick('repair','within')).price,'1/25')
 assert.equal((await pick('outside','outside')).passExample,null)
 assert.equal((await pick('conflict','inconsistent')).interval,null)
 assert(await p.isHidden(id('Range')));assert(await p.isHidden(id('Witnesses')))
 await pick('ring','unbounded');await pick('none','unbounded')
 await pick('small','within')
 await p.selectOption(id('Decision'),'accept');await fill('Note','Use on the plane under the chosen conditions.')
 const receipt=await save('SaveReport'),recID=(await save('ReportPin')).trim()
 assert.equal(hash(receipt),recID)
 assert.equal((await E.verify(held,receipt,recID)).human.decision,'accept')
 await p.fill('#tlRows [data-col=radius]','0.03')
 await gone('Report')
 assert.match(await text('Prior'),/Use on the plane/)
 await click('Check');await report('mixed');assert.equal(await p.inputValue(id('Decision')),'open')
 await open(390);await restore(req,stamp);await fit()
 await p.click('#tlReplay summary');await p.setInputFiles(id('ResultFile'),buf(receipt));await pin('Result',recID)
 await click('Verify');await shows('Confirmed');await report('within')
 assert.equal(await p.inputValue(id('Decision')),'open')
 assert.equal(await p.inputValue(id('Note')),'')
 assert.match(await text('Prior'),/Use on the plane/)
 await pin('Result',stamp);await gone('Confirmed');await click('Verify');await shows('Error')
 const changed=JSON.parse(receipt);changed.result.price='0';const fake=api.asJson(changed)
 await p.setInputFiles(id('ResultFile'),buf(fake));await pin('Result',hash(fake))
 await click('Verify');await shows('Error');assert.match(await text('Error'),/does not reproduce/)
 await p.setInputFiles(id('ResultFile'),buf(receipt));await pin('Result',recID)
 await click('Verify');await shows('Confirmed')
 await p.evaluate(()=>{
   const old=File.prototype.arrayBuffer
   File.prototype.arrayBuffer=async function(){
     if(this.name==='case.json'){File.prototype.arrayBuffer=old;await new Promise(r=>window.finishRead=r)}
     return old.call(this)
   }
 })
 await click('Verify');await p.waitForFunction(()=>typeof window.finishRead==='function')
 await p.fill('#tlRows [data-col=radius]','0.02')
 await p.evaluate(()=>window.finishRead())
 await shows('Error');await gone('Confirmed');await gone('Report')
 assert.match(await text('Error'),/during verification/)
 accept();await click('Revise');await choose('direct');await click('Freeze');await shows('Locked')
 const revised=await save('Request');assert.equal(JSON.parse(revised).previous,stamp)
 assert.notEqual(hash(revised),stamp)
 await pick('one','unbounded');await p.fill('#tlRows [data-col=x]','3.0')
 await p.fill('#tlRows [data-col=y]','1');await click('Check');await report('within')
 await p.click('#tlReplay summary');await p.setInputFiles(id('ResultFile'),buf(receipt));await pin('Result',recID)
 await click('Verify');await shows('Error');assert.match(await text('Error'),/different tolerance/)
 console.log('PASS no default, 5 outcomes, revision, independent reopen, stale pin, edited result, decision isolation, change during read')
 for(const model of ['band','line']){
   await open(model==='line'?320:1220)
   await choose(model);await shows('Margin');await fit()
   await click('Freeze');await shows('Locked')
   r=await pick('small','mixed')
   assert.deepEqual(r.interval,['-41/900','41/900'])
   assert.match(await text('Cost'),/27\/3700/)
   assert.match(await text('Witnesses'),/two crossings use/)
   assert(await p.locator('[data-col=x]').first().getAttribute('readonly')!==null)
   await p.click('#tlDerivation summary');await fit()
   const q=await save('Request'),v=await save('SaveReport')
   const proof=await E.verify(await E.reopen(q,hash(q)),v,hash(v))
   assert.deepEqual(proof.result,r)
   accept();await click('Revise');await fill('Eta','27/3700');await click('Freeze');await shows('Locked')
   r=await pick('small','within');assert.equal(r.price,'1/25')
   await pick('conflict','inconsistent')
   accept();await click('Revise');await fill('X','4');await click('Freeze')
   if(model==='band'){await shows('Error');await gone('Locked');assert.match(await text('Error'),/depth 1/)}
   else{
      await shows('Locked');await pick('small','unbounded')
      assert.match(await text('Cost'),/z − 1/)
      assert.match(await text('Witnesses'),/z − 1/)
   }
 }
 await open(320);await fill('X','2');await fill('Y','2');await fill('Delta','0')
 await freeze('plane')
 r=await pick('none','within');assert.equal(r.price,'0')
 await pick('ring','within');await p.fill('#tlRows [data-col=center]','1')
 await click('Check');await report('inconsistent')
 await open(1024)
 const cr=await E.keep({model:'direct',purpose:'first\r\nsecond\rthird',x:'3',y:'1',delta:'0',previous:null})
 await restore(api.asJson(cr.spec),cr.id)
 accept();await click('Revise');await click('Freeze');await shows('Locked')
 assert.equal(await save('Request'),api.asJson(cr.spec))
 assert.deepEqual(errors,[])
 console.log('PASS Chrome offline, exact circle, line, full band, off-line, equality at 27/3700, widths 320 390 1024 1220 1280, unedited line endings')
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
