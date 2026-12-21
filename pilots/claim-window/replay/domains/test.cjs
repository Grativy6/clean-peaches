'use strict'
const fs=require('node:fs'),assert=require('node:assert/strict'),path=require('node:path')
const src=path.resolve(__dirname,'../../work/claim-window-domains')
const {core,metadata,root,api}=require(src+'/domain.cjs')
const {domainDesk}=require(src+'/domains.js')
const {asJson,sha}=api
const digest=x=>sha(new TextEncoder().encode(x))
const reqs={}
const needed=['circle','plane','space']
const results={}
async function run(rawPath){
 await core.ready
 for(const invalid of [null,'','Circle','__proto__','all',0,'circle ','toString','constructor'])await assert.rejects(core.seal(invalid))
 const examples={original:'+++',definition:'+++',plane:'++-',circle:'+--',weaker:'???',omitted:'???',newProof:'+++',scale:'+++',reverseGuard:'+++',decimal:'+++',premise:'+++',echo:'???'}
 for(const [i,name] of needed.entries()){
   const r=reqs[name]=await core.seal(name,'Check final position')
   assert(Object.isFrozen(r.spec))
   const s=asJson(r.spec)
   assert.deepEqual(await core.reopen(s,r.id),r)
   await assert.rejects(core.reopen(s+' ',r.id))
   await assert.rejects(core.reopen(s.replace('Check final','Change final'),r.id))
   for(const update of [{domain:'all'},{definitionDigest:'f'.repeat(64)},{baseRequest:'a'.repeat(64)},{domain:name==='space'?'circle':'space'},{originalDigest:'e'.repeat(64)},{extra:true},{otherRequirements:'waived'}]){
      const altered=asJson({...r.spec,...update})
      await assert.rejects(core.reopen(altered,await digest(altered)))
   }
   const dupe=s.replace('"domain":', '"domain": "space", "domain":')
   await assert.rejects(core.reopen(dupe,await digest(dupe)))
   const cases=results[name]={}
   for(const [key,vector] of Object.entries(examples)){
      const a=cases[key]=await core.sample(r,key)
      assert.equal(a.result,({'+':'covered','-':'counterexample','?':'review'})[vector[i]],key+' '+name)
      if(a.result==='counterexample')assert.deepEqual(a.transformation.witness.b,key==='circle'?[4,0,1]:[0,0,0])
      for(const [j,use] of needed.entries()){
         const t=core.transfer(a,use)
         assert.equal(t.fromScopeAlone,j<=i)
         if(['circle','plane','definition','original'].includes(key))assert.equal(t.forThisFormula,vector[j]==='+')
      }
      const receipt=await core.receipt(r,a,'more','My note is separate from the computed result.')
      assert((await core.verifyReceipt(r,asJson(receipt.body),receipt.pin)).report.result===a.result)
      const copy=structuredClone(a)
      copy.result='covered';copy.transformation.domainOfAgreement='space'
      await assert.rejects(core.receipt(r,copy))
      assert.throws(()=>core.transfer(copy,'space'),/Recompute/)
      const restored=await core.verifyReceipt(r,asJson(receipt.body),receipt.pin)
      assert.deepEqual(core.transfer(restored.report,'space'),core.transfer(a,'space'))
   }
   const revised=await core.seal(name,'Check final position',r.id)
   assert.notEqual(revised.id,r.id)
   await assert.rejects(core.receipt(revised,cases.plane))
 }
 assert.equal(new Set(Object.values(reqs).map(r=>r.id)).size,3)
 for(const [key,x] of Object.entries(results.plane)){
    const rec=await core.receipt(reqs.plane,x,'use','Human declared a choice')
    assert.equal(rec.body.checked.result,x.result)
    await assert.rejects(core.verifyReceipt(reqs.circle,asJson(rec.body),rec.pin))
    const fake=structuredClone(rec.body);fake.checked.result='trust me'
    const raw=asJson(fake)
    await assert.rejects(core.verifyReceipt(reqs.plane,raw,await digest(raw)))
 }
 console.log('PASS 36 domain comparisons, 108 later-use checks, no default, independent pins, wrong requests, forged verdicts, revisions and notes')
 const known=require(src+'/circle.json')
 const raw=Buffer.from('controlled synthetic inspection')
 // Deliberately inject changed observations below the trusted parser to isolate the policy.
 for(const [tag,edit] of [
   ['other definition',c=>c.rows.find(v=>v.name==='CollisionRing.C').digest='a'.repeat(64)],
   ['same name wrong kind',c=>c.rows.find(v=>v.name==='WindowBridge.lastX').kind='axiom'],
   ['new axiom',c=>c.axioms.push('["FalsePromise"]')],
   ['unknown formula',c=>c.rows.find(v=>v.name==='WindowBridge.lastX').digest='d'.repeat(64)],
   ['changed Lean',c=>c.lean='1111'],
   ['weaker',c=>c.rows.at(-1).digest=root.cases.weaker.observed.rows.at(-1).digest],
   ['missing',c=>{c.rows[0]={kind:'absent',name:c.rows[0].name}}],
   ['domain changed',c=>c.rows.find(v=>v.name==='CollisionRing.onCircle').digest='f'.repeat(64)]
 ]){
    const v=structuredClone(known.observed);v.raw=await sha(raw);edit(v)
    const model=domainDesk(root,require(src+'/../claim-window-meaning/rules.json'),metadata,known,{...api,inspectLean:async()=>v})
    const a=await model.readFile(reqs.circle,raw)
    assert.equal(a.result,'review',tag)
 }
 console.log('PASS eight controlled metadata changes. No scope choice rescues an unrelated changed requirement.')
 if(rawPath){
    let data=fs.readFileSync(rawPath)
    const a=await core.readFile(reqs.circle,data)
    assert.deepEqual(a,results.circle.circle)
    const b=await core.readFile(reqs.plane,data)
    assert.equal(b.result,'counterexample')
    data=data.at(-1)===10?data.subarray(0,data.length-1):Buffer.concat([data,Buffer.from('\n')])
    const c=await core.readFile(reqs.circle,data)
    assert.equal(c.machine.replayed,null)
    assert.equal(c.result,'unverified')
    assert.equal(c.transformation.requestedAgreement,true)
    const rec=await core.receipt(reqs.circle,c)
    await assert.rejects(core.verifyReceipt(reqs.circle,asJson(rec.body),rec.pin))
    assert.equal((await core.verifyReceipt(reqs.circle,asJson(rec.body),rec.pin,c)).report.result,'unverified')
    await assert.rejects(core.verifyReceipt(reqs.circle,asJson(rec.body),rec.pin,structuredClone(c)))
    console.log('PASS actual export and new bytes with unchanged formula. No proof replay inherited. Unseen-file comparison requires new inspection.')
 }
}
run(process.argv[2]).catch(e=>{console.error(e);process.exitCode=1})
