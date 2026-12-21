'use strict'
// The recipient supplies their own request and pin. A job never supplies the anchor.
function makeFormulaJobs(domain,proofs,api){
 const M=api.parser()
 const {asJson,demand,sha}=api
 const hash=s=>sha(new TextEncoder().encode(s))
 const inspected=new WeakSet()
 if(proofs.extra){
   for(const r of proofs.extra.records){
     if(r.region==='circle')M.presets[r.id]=[r.id==='seventh'?'Seventh point':'Ninth point',r.formula]
   }
 }
 const spellings={base:'original',circle:'circle',plane:'plane',zero:'definition'}
 async function build(anchor,input){
    const h=await domain.reopen(asJson(anchor.spec),anchor.id)
    const region=h.spec.domain
    const detail=M.inspect(input,region)
    const lean=M.generate(input,region)
    const digest=await hash(lean)
    const matches=r=>r.digest===digest&&r.region===region
    const batch=proofs.records.some(matches)?proofs:proofs.extra
    const record=batch?.records.find(matches)
    if(record)demand(record.outcome===detail.coverage[region].status&&record.degree===detail.degree,'Proof conflict. Review the records.')
    let receipt=null
    if(record){
       // Recover the actual namespaced source used in the checked combined file.
       const expanded=M.generate(input,region,record.namespace)
       demand(await hash(expanded)===record.batchDigest,'Different compiled example.')
       receipt={id:record.id,module:record.namespace,term:record.expression,replay:batch.replay.raw,
           statement:'WindowBridge.'+record.namespace+'.verdict',batchSource:record.batchDigest,
           case:spellings[record.id]||null}
    }
    const job={format:'claim-window.formula-task/1',request:h.id,scope:region,base:h.spec.baseRequest,
        quantity:h.spec.target,detail,proofSource:digest,library:proofs.library['Formula.lean'],
        scopeLimit:'Checks the displayed formula only. Other request obligations and personal judgment remain separate.'}
    const text=asJson(job),pin=await hash(text)
    const result={job,text,lean,pin,receipt}
    function seal(x){if(x&&typeof x==='object'){Object.values(x).forEach(seal);Object.freeze(x)}}
    seal(result);inspected.add(result)
    return result
 }
 async function readJob(held,raw,id){
    demand(typeof raw==='string'&&raw.length<160000&&typeof id==='string'&&/^[0-9a-f]{64}$/.test(id),'Use a small job with the separate 64-character fingerprint.')
    demand(await hash(raw)===id,'Formula file fingerprint mismatch.')
    const parsed=JSON.parse(raw)
    demand(parsed?.request===held.id,'Wrong request. Reopen the retained request for this job.')
    const fresh=await build(held,parsed?.detail?.input)
    demand(raw===fresh.text&&fresh.pin===id,'The fields or computed result do not reproduce.')
    return fresh
 }
 function link(x,report){
    demand(inspected.has(x),'Recompute this task.')
    domain.transfer(report,report.domain)
    demand(report.request===x.job.request,'Requests differ.')
    if(!x.receipt)return {status:'unbound',why:'This expression needs a local Lean replay to obtain its structural fingerprint.'}
    if(!report.transformation.environmentOK)return {status:'unbound',why:'Other definitions or library conditions changed.'}
    if(report.transformation.definition!==x.receipt.term)return {status:'different',why:'The compiled expression and submitted definition have different fingerprints. They may still be mathematically equivalent.'}
    return {status:'same',delivery:report.delivery,term:x.receipt.term,replayKnown:!!report.machine.replayed,
      why:'Exact expression match. The file’s other requirements and proof status are checked separately.'}
 }
 return {build,readJob,link,presets:M.presets}
}
if(typeof module!=='undefined')module.exports={makeFormulaJobs}
