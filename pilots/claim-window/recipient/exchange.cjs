'use strict'
// Clean browser contexts. Batch local downloads and explicitly reopen the saved inputs.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const {chromium}=require('playwright'),{pathToFileURL}=require('node:url')
const sha=raw=>require('node:crypto').createHash('sha256').update(raw).digest('hex')
const [source,receiver,dest]=process.argv.slice(2)
const purpose='Room A teaching case · 3 cm at Blue’s target.\nCheck the whole circle assumption separately.'
const note='Demonstration only · Reviewer A wants evidence of the 1 cm circle bound.'
const exactNote='Demonstration only · Reviewer A would use this on the circle.'
const exactPurpose='Exact horizontal position for each velocity on the circle. A separate plane test follows.'
const residual='(2*x+2*y+z-9)*(x-y)/7'
const replies={
   'both':'x/2+(2*z-1)^2/1000+'+residual,
   'target':'x/2+(2*z-1)^2/900+'+residual,
   'evidence':'x/2+(27-8*x-2*z)*(7+2*z)/8100+53*(9*x/2-x^2-y^2-z^2)/4500',
   'neither':'x/2+1'
}
const expected={both:[true,'holds'],target:[true,'fails'],evidence:[false,'holds'],neither:[false,'fails']}
const packets=new Map()
const issued=[]
const kept=name=>packets.get(name)
function store(name,text,pin){
 assert.equal(sha(text),pin)
 assert.ok(!packets.has(name))
 packets.set(name,{text,pin})
 issued.push(name)
}
async function main(){
 const b=await chromium.launch({channel:'chrome',headless:true})
 const errors=[],summary={}
 try{
   let p
   async function fresh(file,width){
     if(p)await p.context().close()
     p=await b.newPage({offline:true,acceptDownloads:true,viewport:{width,height:900}})
     p.setDefaultTimeout(5500)
     p.on('pageerror',e=>errors.push(e.message))
     p.on('request',r=>{if(!/^(file|blob):/.test(r.url()))errors.push('external request')})
     p.on('dialog',d=>d.accept())
     await p.goto(pathToFileURL(file).href)
   }
   const click=id=>p.click('#'+id)
   const fill=(id,t)=>p.fill('#'+id,t)
   const visible=id=>p.waitForSelector('#'+id+':visible')
   const read=id=>p.textContent('#'+id)
   const select=(id,v)=>p.selectOption('#'+id,v)
   const upload=(id,buffer)=>p.setInputFiles('#'+id,{name:'teaching.json',mimeType:'application/json',buffer:Buffer.from(buffer)})
   const save=async id=>{
     const [dl]=await Promise.all([p.waitForEvent('download'),click(id)])
     return fs.readFileSync(await dl.path(),'utf8')
   }
   const record=async(name,file,stamp)=>store(name,await save(file),(await save(stamp)).trim())
   const fit=async()=>assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
   const openPair=async(name,field,pin,action)=>{
      await upload(field,kept(name).text); await fill(pin,kept(name).pin); await click(action)
   }
   const domain=async key=>{await p.click('[data-need="'+key+'"]');await click('dFreeze');await visible('dmLocked')}
   const run=async key=>{await p.click('[data-run="'+key+'"]');await visible('dReport')}
   const verdict=async()=>p.getAttribute('#dReport','data-verdict')
   await fresh(source,1280)
   await fill('dPurpose',exactPurpose)
   await domain('circle')
   await record('ask-circle','dSave','dPin')
   await run('circle');assert.equal(await verdict(),'covered')
   await select('dDecision','use');await fill('dNote',exactNote)
   await record('answer-circle','dReceipt','dReceiptPin')
   await select('dNext','plane')
   assert.match(await read('dSpecific'),/4, 0, 1/)
   assert.equal(await save('dSave'),kept('ask-circle').text)
   await click('dRevise')
   await domain('plane')
   await record('ask-plane','dSave','dPin')
   assert.equal(JSON.parse(kept('ask-plane').text).previous,kept('ask-circle').pin)
   assert.equal(await p.inputValue('#dDecision'),'undecided')
   assert.equal(await p.inputValue('#dNote'),'')
   await run('circle');assert.equal(await verdict(),'counterexample')
   await record('answer-plane','dReceipt','dReceiptPin')
   await fresh(source,1280)
   await click('dOpen');await openPair('ask-plane','dFile','dPinInput','dRestore');await visible('dmLocked')
   await run('definition');assert.equal(await verdict(),'covered')
   await record('add-zero','dReceipt','dReceiptPin')
   await run('weaker');assert.equal(await verdict(),'review')
   await record('weaker','dReceipt','dReceiptPin')
   const first=JSON.parse(kept('answer-circle').text),second=JSON.parse(kept('answer-plane').text)
   assert.equal(first.checked.delivery,second.checked.delivery)
   assert.notEqual(first.checked.request,second.checked.request)
   assert.deepEqual(second.checked.transformation.witness.b,[4,0,1])
   assert.equal(second.human.review,'undecided')
   summary.delivery=first.checked.delivery
   await fresh(source,1280)
   await p.click('[data-tab="tolerance"]')
   await p.click('[data-assume="band"]')
   for(const [k,v] of Object.entries({X:'3',Y:'1',Eta:'0.01',Delta:'3/100',Purpose:purpose}))await fill('tl'+k,v)
   await click('tlFreeze');await visible('tlLocked')
   await record('ask-3cm','tlRequest','tlPin')
   assert.equal(JSON.parse(kept('ask-3cm').text).purpose,purpose)
   await click('tlAdd')
   await p.fill('#tlRows [data-col="center"]','0.0015')
   await p.fill('#tlRows [data-col="radius"]','1/400')
   await click('tlCheck');await visible('tlReport')
   await select('tlDecision','more');await fill('tlNote',note)
   await record('report-3cm','tlSaveReport','tlReportPin')
   const prior=JSON.parse(kept('report-3cm').text)
   assert.deepEqual(prior.result.interval,['-83/3600','11/360'])
   assert.equal(prior.result.status,'mixed')
   summary.outcomes={}
   for(const [key,input] of Object.entries(replies)){
      if(key==='evidence'){
        assert.equal(await save('tlSaveReport'),kept('report-3cm').text)
        assert.equal(await save('tlRequest'),kept('ask-3cm').text)
        await fresh(source,1280)
        await p.click('[data-tab="tolerance"]');await click('tlLoad')
        await openPair('ask-3cm','tlSource','tlSourceID','tlRestore');await visible('tlLocked')
        await click('tlReplay > summary')
        await openPair('report-3cm','tlResultFile','tlResultID','tlVerify');await visible('tlConfirmed')
        assert.equal(await p.inputValue('#tlDecision'),'open')
        await select('tlDecision','more');await fill('tlNote',note)
      }
      await fill('caInput',input);await click('caCheck');await visible('caPanel')
      await record(key,'caSave','caPin')
      const output=JSON.parse(kept(key).text)
      assert.deepEqual([output.atTarget,output.admissible],expected[key])
      assert.match(await read('caProofTitle'),/no matching example proof/)
      assert.ok(!kept(key).text.includes(note))
      summary.outcomes[key]=[output.atTarget,output.admissible,output.target.error]
   }
   assert.equal(await save('tlSaveReport'),kept('report-3cm').text)
   assert.equal(await save('tlRequest'),kept('ask-3cm').text)
   console.log('Sender',JSON.stringify(summary))
   await fresh(receiver,390)
   await p.click('[data-tab="tolerance"]');await click('tlLoad')
   await openPair('ask-3cm','tlSource','tlSourceID','tlRestore');await visible('tlLocked')
   await click('tlReplay > summary')
   await openPair('report-3cm','tlResultFile','tlResultID','tlVerify');await visible('tlConfirmed')
   assert.ok((await read('tlPrior')).includes(note))
   assert.equal(await p.inputValue('#tlDecision'),'open')
   assert.equal(await p.inputValue('#tlNote'),'')
   await record('recipient-open','tlSaveReport','tlReportPin')
   const freshReceipt=JSON.parse(kept('recipient-open').text)
   assert.deepEqual(freshReceipt.result,prior.result)
   assert.deepEqual(freshReceipt.human,{decision:'open',note:''})
   await click('caOpen > summary')
   for(const key of Object.keys(replies)){
      await openPair(key,'caFile','caStamp','caVerify')
      await visible('caChecked')
      assert.equal(await save('caSave'),kept(key).text)
      assert.equal(await p.inputValue('#tlDecision'),'open')
      await fit()
   }
   await openPair('both','caFile','caStamp','caVerify');await visible('caChecked')
   await fill('caInput','x/2+1')
   assert.equal(await p.isVisible('#caPanel'),false)
   // A changed claim with its own recomputed pin must still agree with the actual rule.
   const edited=JSON.parse(kept('target').text)
   edited.admissible='holds'
   const wrong=JSON.stringify(edited,null,2)+'\n'
   await upload('caFile',wrong);await fill('caStamp',sha(wrong));await click('caVerify')
   await visible('caError');assert.equal(await p.isVisible('#caPanel'),false)
   // A change to the comparison's measurements also invalidates the candidate.
   await p.fill('#tlRows [data-col="radius"]','0.004')
   await click('tlCheck');await visible('tlReport');await click('caOpen > summary')
   await openPair('both','caFile','caStamp','caVerify');await visible('caError')
   assert.equal(await p.isVisible('#caPanel'),false)
   console.log('Reopened in separate 390 px session, four candidate records reproduced. Changed claim and changed measurement refused.')
   await fresh(receiver,1180)
   await click('dOpen');await openPair('ask-circle','dFile','dPinInput','dRestore');await visible('dmLocked')
   await click('dRecheck > summary')
   await openPair('answer-plane','dReceiptFile','dReceiptExpected','dRecall')
   await visible('dError');assert.equal(await p.isVisible('#dReport'),false)
   await openPair('answer-circle','dReceiptFile','dReceiptExpected','dRecall')
   await visible('dVerified')
   summary.restoredDomain={choice:await p.inputValue('#dDecision'),note:await p.inputValue('#dNote'),message:await read('dVerified')}
   console.log('Domain reopening',JSON.stringify(summary.restoredDomain))
   assert.equal(await verdict(),'covered')
   assert.ok((await read('dVerified')).length>0)
   if(await p.locator('#dEarlier').count()){
     assert.equal(summary.restoredDomain.choice,'undecided')
     assert.equal(summary.restoredDomain.note,'')
     assert.equal(await read('dEarlierNote'),exactNote)
     assert.match(await read('dEarlierChoice'),/would use/)
     await record('domain-open','dReceipt','dReceiptPin')
     const open=JSON.parse(kept('domain-open').text)
     assert.equal(open.human.review,'undecided')
     assert.equal(open.human.notes,'')
     assert.deepEqual(open.checked,first.checked)
     await select('dDecision','decline')
     await fill('dNote','Demonstration only · Reviewer B needs a larger input set.')
     await record('domain-recipient','dReceipt','dReceiptPin')
     const personal=JSON.parse(kept('domain-recipient').text)
     assert.deepEqual(personal.checked,first.checked)
     assert.equal(personal.human.review,'decline')
     assert.equal(personal.human.notes.includes('Reviewer A'),false)
     assert.equal(await save('dEarlierFile'),kept('answer-circle').text)
     assert.equal((await save('dEarlierStamp')).trim(),kept('answer-circle').pin)
     await p.setViewportSize({width:320,height:840})
     await fit()
     await run('definition')
     assert.ok(await p.isHidden('#dEarlier'))
     assert.equal(await read('dEarlierNote'),'')
     assert.equal(await p.inputValue('#dDecision'),'undecided')
     assert.equal(await p.inputValue('#dNote'),'')
   }else{
     assert.equal(summary.restoredDomain.choice,'use')
     assert.equal(summary.restoredDomain.note,exactNote)
   }
   await fit()
   assert.deepEqual(errors,[])
   for(const [k,r] of packets){
     fs.writeFileSync(path.join(dest,k+'.json'),r.text,{flag:'wx'})
     fs.writeFileSync(path.join(dest,k+'.sha256'),r.pin+'\n',{flag:'wx'})
   }
   fs.writeFileSync(path.join(dest,'exchange.json'),JSON.stringify({issued,summary},null,2)+'\n',{flag:'wx'})
 }finally{await b.close()}
}
main().catch(e=>{console.error(e.stack);process.exitCode=1})
