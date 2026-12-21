'use strict'
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const src=path.resolve(__dirname,'../../work/claim-window-formulas')
const {jobs}=require(src+'/task.cjs')
const {root,core,api}=require(src+'/../claim-window-domains/domain.cjs')
const {asJson,sha}=api
const hash=text=>sha(Buffer.from(text))
const all=[...require(src+'/checked.json').records,...require(src+'/more.json').records]
async function main(){
 const requests={}
 for(const s of ['circle','plane','space'])requests[s]=await core.seal(s,'Example')
 const {circle,plane,space}=requests
 assert.equal(all.length,41)
 for(const row of all){
   const q=requests[row.region]
   const got=await jobs.build(q,row.formula)
   assert.equal(got.receipt?.term,row.expression)
   assert.equal(got.receipt?.id,row.id)
   assert.equal(got.job.detail.coverage[row.region].status,row.outcome)
   const fresh=await jobs.readJob(q,got.text,got.pin)
   assert.equal(fresh.lean,got.lean)
   if(got.receipt.case){
     const report=await core.sample(q,got.receipt.case)
     assert.equal(jobs.link(got,report).status,'same')
     assert.equal(got.job.detail.coverage[row.region].status==='equal',report.transformation.requestedAgreement)
   }
 }
 const x=await jobs.build(plane,jobs.presets.circle[1])
 const sample=await core.sample(plane,'circle')
 assert.equal(jobs.link(x,sample).status,'same')
 assert.equal(jobs.link(x,await core.sample(plane,'plane')).status,'different')
 assert.throws(()=>jobs.link(structuredClone(x),sample))
 assert.throws(()=>jobs.link(x,structuredClone(sample)))
 assert.throws(()=>jobs.link(x,{}))
 const foreign=await core.sample(circle,'circle')
 assert.throws(()=>jobs.link(x,foreign))
 await assert.rejects(jobs.readJob(space,x.text,x.pin))
 for(const edit of [a=>a.detail.coverage.plane.status='equal',a=>a.detail.input='x/2',a=>a.proofSource='4'.repeat(64),a=>a.detail.witness=false,a=>a.detail.expression='import Foo',a=>a.claims='I passed']){
   const t=JSON.parse(x.text);edit(t);const s=asJson(t)
   await assert.rejects(jobs.readJob(plane,s,await hash(s)))
 }
 const lookalike=await jobs.build(plane,'x/2 + (2*x+2*y+z-9)*1')
 assert.equal(lookalike.receipt,null)
 assert.equal(jobs.link(lookalike,await core.sample(plane,'plane')).status,'unbound')
 assert.equal((await jobs.build(plane,'1/3 + x/2')).job.detail.coverage.plane.witness.difference,'1/3')
 assert.equal((await jobs.build(plane,'x/2 + (2*x+2*y+z-9)^4')).job.detail.coverage.plane.status,'equal')
 console.log('PASS all 41 jobs and round trips, 12 exact associations, input changes, altered claims, stale comparisons, changed domains and unlisted bodies')
 if(process.argv[2]){
    const bytes=fs.readFileSync(process.argv[2])
    const report=await core.readFile(plane,bytes)
    assert.equal(jobs.link(x,report).status,'same')
    const tampered=bytes.at(-1)===10?bytes.subarray(0,bytes.length-1):Buffer.concat([bytes,Buffer.from('\n')])
    const fresh=await core.readFile(plane,tampered)
    const binding=jobs.link(x,fresh)
    assert.equal(binding.status,'same')
    assert(!binding.replayKnown)
    assert.equal(await hash(bytes),report.delivery)
    console.log('PASS expression binding on the actual submission and distinct bytes. Replaying a term grants no fresh file a checker badge.')
 }
}
main().catch(e=>{console.error(e.stack);process.exitCode=1})
