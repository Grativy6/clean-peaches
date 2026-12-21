'use strict'
// All externally supplied inputs are data. The frozen request and rules come only from this edition.
function domainDesk(base,library,proofs,added,api){
 const {demand,sha,asJson,inspectLean,compareLean,compareScope}=api
 const eq=(x,y)=>JSON.stringify(x)===JSON.stringify(y)
 const hash=text=>sha(new TextEncoder().encode(text))
 const hex=v=>typeof v==='string'&&/^[0-9a-f]{64}$/.test(v)
 const allowed=(o,k)=>typeof k==='string'&&Object.hasOwn(o,k)
 const regions={
    circle:{name:'Circle',meaning:'All collision velocities on the specified circle.',def:'WindowBridge.Domains.Circle',rank:0},
    plane:{name:'Plane',meaning:'Every real vector satisfying 2x + 2y + z = 9.',def:'WindowBridge.Domains.Plane',rank:1},
    space:{name:'Whole space',meaning:'Every real velocity vector (x, y, z).',def:'WindowBridge.Domains.Space',rank:2}
 }
 const d='WindowBridge.Domains.',a='WindowBridge.RoomA.',q='WindowBridge.lastX'
 const rewrites={
   original:{term:q,full:'space',label:'Original',law:d+'original_all'},
   zero:{term:'WindowBridge.Meaning.AddedZero',full:'space',label:'Add zero',law:d+'added_zero_all'},
   plane:{term:'WindowBridge.Meaning.OnPlane',full:'plane',label:'Plane edit',law:d+'plane_law'},
   circle:{term:a+'CircleOnly',full:'circle',label:'Circle edit',law:d+'circle_law'}
 }
 const samples={...base.cases,circle:added}
 const req=base.request,terms=proofs.terms.expressions,pin=base.kept
 const rawMap=new Map(Object.entries(samples).map(([id,x])=>[x.observed.raw,id]))
 const before=req.targets.find(t=>t.name===q)
 const val=v=>v&&typeof v==='object'&&!Array.isArray(v)
 const textOk=(s,n)=>typeof s==='string'&&s.length<=n&&!/[\u0000-\u0008\u000b\u000c\u000e-\u001f\u202a-\u202e\u2066-\u2069]/u.test(s)
 const evaluated=new WeakSet()
 function freeze(o){for(const v of Object.values(o))if(val(v)||Array.isArray(v))freeze(v);return Object.freeze(o)}
 const ready=(async()=>{
    demand(await hash(asJson(req))===pin&&library.book.request===pin&&pin===library.pin&&pin===proofs.terms.base,'Base request mismatch.')
    demand(proofs.terms.export===proofs.proofs.raw&&proofs.terms.revision===req.lean&&library.book.export===library.checks.raw,'Proof identity mismatch.')
    demand(req.targets.length===79&&before.digest===terms[q]&&rawMap.size===Object.keys(samples).length,'Request table mismatch.')
    for(const item of req.targets)if(terms[item.name])demand(item.digest===terms[item.name],'Template meaning changed.')
    for(const v of Object.values(regions))demand(hex(terms[v.def]),'Domain expression unavailable.')
    for(const v of Object.values(rewrites))demand(hex(terms[v.term])&&proofs.names.includes(v.law),'Missing formula evidence.')
    demand(proofs.names.includes(d+'transfer')&&proofs.names.includes(d+'circle_failure')&&proofs.names.includes(d+'plane_failure'),'Missing comparison theorem.')
    for(const field of ['OnPlane','AddedZero'])demand(terms['WindowBridge.Meaning.'+field]===library.book.rules[field],'Inherited rule changed.')
    demand(terms[rewrites.circle.term]===added.observed.rows.find(s=>s.name===q)?.digest,'Room A claim is not bound.')
    return true
 })()
 function specification(domain,purpose,previous){
    demand(allowed(regions,domain),'Choose the circle, plane or whole space first.')
    demand(textOk(purpose,1600),'Use a short plain-text description of your use.')
    demand(previous===null||hex(previous),'Invalid predecessor fingerprint.')
    const r=regions[domain]
    return {format:'claim-window.domain-request/1',baseRequest:pin,
      question:'Keep the PAL Room 00 promises. Preserve lastX(b) = b[0]/2 on the selected input domain.',
      purpose,domain,definition:r.def,meaning:r.meaning,definitionDigest:terms[r.def],
      target:q,originalDigest:before.digest,otherRequirements:'Keep the 55 theorems and 23 other definitions of PAL-v2. Only certified rewrites are eligible.',
      requiredAgreement:'Set.EqOn submitted WindowBridge.lastX '+r.def,
      ruleExport:proofs.proofs.raw,priorRules:library.checks.raw,previous}
 }
 async function seal(domain,purpose='',previous=null){
    await ready
    const spec=specification(domain,purpose,previous)
    return freeze({spec,id:await hash(asJson(spec))})
 }
 function parse(raw){
    demand(typeof raw==='string'&&raw.length<220000,'Please use the saved JSON file.')
    let obj
    try{obj=JSON.parse(raw)}catch{throw Error('Cannot read that JSON file.')}
    demand(val(obj)&&raw===asJson(obj),'Use the original file. Its formatting or fields have changed.')
    return obj
 }
 async function reopen(raw,id){
    demand(hex(id),'Supply the 64-character request fingerprint you kept separately.')
    const s=parse(raw)
    demand(id===await hash(raw),'The request fingerprint differs. Your current request is unchanged.')
    const held=await seal(s.domain,s.purpose,s.previous)
    demand(eq(held.spec,s)&&held.id===id,'The request does not match the supported scope and pinned rules.')
    return held
 }
 async function validated(anchor){
    demand(val(anchor)&&val(anchor.spec),'Freeze or reopen a request first.')
    return reopen(asJson(anchor.spec),anchor.id)
 }
 function witness(rule,id){
    if(rule==='plane'&&id==='space')return {b:[0,0,0],asked:'0',returned:'−9',proof:d+'plane_failure',values:'WindowBridge.Meaning.at_zero'}
    if(rule==='circle'&&id!=='circle')return {b:[4,0,1],asked:'2',returned:'0',proof:d+'circle_failure',values:a+'separator'}
    return null
 }
 const subset=(need,have)=>regions[need].rank<=regions[have].rank
 function interpret(anchor,obs){
    const r=anchor.spec.domain
    demand(hex(obs.raw)&&obs.rows.length===req.targets.length,'Incomplete submission.')
    const id=rawMap.get(obs.raw),example=id?samples[id]:null
    if(example)demand(eq(example.observed,obs),'The recorded proof and the newly read inventory disagree.')
    const diff=compareLean(req,obs)
    const prior=compareScope(req,obs,diff,library)
    const row=diff.rows.find(x=>x.name===q)
    const other=prior.entries.filter(x=>x.name!==q)
    const fixed=diff.leanMatches&&!diff.extra.length&&diff.rows.every(x=>x.kind!=='def'||x.name===q||x.state==='match')
    const rule=fixed&&['changed','match'].includes(row.state)?Object.keys(rewrites).find(k=>terms[rewrites[k].term]===row.received):null
    const form=rule?rewrites[rule]:null
    const local=form?subset(r,form.full):null
    const failures=other.filter(x=>x.status!=='equivalent')
    const allClear=local===true&&!failures.length
    const status=local===false?'counterexample':!allClear?'review':!example?'unverified':'covered'
    const decision={
      format:'claim-window.domain-check/1',request:anchor.id,domain:r,delivery:obs.raw,
      machine:{replayed:example?{leanchecker:example.leanchecker,lean4lean:example.lean4lean,source:example.source}:null,
        names:diff.rows.filter(x=>x.kind==='thm'&&x.state!=='missing'&&x.state!=='wrong kind').length,
        statements:diff.rows.filter(x=>x.kind==='thm'&&x.state==='match').length,
        definitions:diff.rows.filter(x=>x.kind==='def'&&x.state==='match').length,
        lean:obs.lean,leanMatches:diff.leanMatches,extraAxioms:diff.extra,allAxioms:obs.axioms,
        differences:diff.rows.filter(x=>x.state!=='match'),strict:diff.matches},
      transformation:{rule:rule||null,definition:row.received,reference:row.expected,domainOfAgreement:form?.full||null,
        scopeMeaning:'Largest of these three nested domains proved for this formula, not necessarily the full equality set.',
        requestedAgreement:local,witness:form?witness(rule,r):null,
        theorem:form?.law||null,ruleExport:proofs.proofs.raw,priorExport:library.checks.raw,
        uses:form?['side_transport','smooth_transport','depth_transport'].map(x=>d+x):[],
        independentChanges:other,blocked:failures.map(x=>x.name),environmentOK:fixed},
      result:status,
      questions:['Did the chosen region capture the intended use?','Do the stipulated inputs and physical assumptions describe that use?','Are the imported meanings, source and separately kept reference trustworthy?']}
    evaluated.add(decision)
    return freeze(decision)
 }
 async function sample(anchor,key){
   const original=await validated(anchor)
   demand(allowed(samples,key),'Unknown example.')
   return interpret(original,samples[key].observed)
 }
 async function readFile(anchor,bytes,pause){
   const original=await validated(anchor)
   return interpret(original,await inspectLean(bytes,req.targets,false,pause))
 }
 function transfer(report,next){
   demand(evaluated.has(report),'Recompute the comparison from original data before checking another use.')
   demand(allowed(regions,next)&&allowed(regions,report.domain),'Unknown follow-on domain.')
   const t=report.transformation,source=report.domain
   return {requested:source,next,fromScopeAlone:subset(next,source),generalTheorem:d+'transfer',
      firstEstablished:report.result==='covered',forThisFormula:t.domainOfAgreement?subset(next,t.domainOfAgreement):null,
      theorem:t.theorem,remainder:d+'remaining',
      witness:t.rule?witness(t.rule,next):null}
 }
 async function receipt(anchor,report,review='undecided',notes=''){
   const h=await validated(anchor)
   demand(evaluated.has(report),'Recompute the comparison from original data.')
   demand(h.id===report?.request&&h.spec.domain===report?.domain,'This result belongs to another request.')
   demand(['undecided','more','decline','use'].includes(review)&&textOk(notes,2200),'Invalid judgment or note.')
   const body={format:'claim-window.domain-receipt/1',original:h.spec,checked:report,
     human:{review,notes,scope:'A stated human choice. This is not an authenticated signature, an override of the evidence, or a timestamp.'}}
   return freeze({body,pin:await hash(asJson(body))})
 }
 async function verifyReceipt(anchor,raw,receiptPin,current=null){
   const h=await validated(anchor),doc=parse(raw)
   demand(hex(receiptPin)&&await hash(raw)===receiptPin,'Receipt fingerprint mismatch.')
   demand(eq(doc.original,h.spec)&&doc.checked?.request===h.id,'This comparison belongs to a different frozen request.')
   const key=rawMap.get(doc.checked.delivery)
   let actual
   if(key)actual=await sample(h,key)
   else{
      demand(evaluated.has(current)&&current.delivery===doc.checked.delivery&&current.request===h.id,'Read the original Lean export against this request before verifying its comparison.')
      actual=current
   }
   demand(eq(doc.checked,actual),'The recorded verdict does not reproduce.')
   const recomputed=await receipt(h,actual,doc.human?.review,doc.human?.notes)
   demand(recomputed.pin===receiptPin&&eq(doc,recomputed.body),'Unsupported or extra receipt fields.')
   return {report:actual,human:doc.human,key:key||null}
 }
 return {ready,regions:freeze(regions),rewrites:freeze(rewrites),seal,reopen,sample,readFile,transfer,receipt,verifyReceipt}
}
if(typeof module!=='undefined')module.exports={domainDesk}
