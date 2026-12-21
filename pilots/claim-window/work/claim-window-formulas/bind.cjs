'use strict'
// Read names and actual structural signatures from the checked export.
const fs=require('node:fs'),path=require('node:path')
const {api,metadata,root}=require('../claim-window-domains/domain.cjs')
const required=metadata.terms.expressions
const expected={base:'WindowBridge.lastX',zero:'WindowBridge.Meaning.AddedZero',circle:'WindowBridge.RoomA.CircleOnly',plane:'WindowBridge.Meaning.OnPlane'}
function checkEnvironment(snapshot){
 api.demand(snapshot.lean===root.request.lean&&snapshot.axioms.every(s=>root.request.allowedAxioms.includes(s)),'Toolchain or axioms differ.')
}
async function bind(file,jobs){
 const markers=jobs.map(j=>'WindowBridge.'+j.namespace+'.returned')
 const terms=[...markers,'WindowBridge.lastX','WindowBridge.Domains.Circle','WindowBridge.Domains.Plane','WindowBridge.Domains.Space']
 const inventory=await api.inspectLean(fs.readFileSync(file),terms.map(name=>({name,kind:'def'})))
 checkEnvironment(inventory)
 const dict={}
 for(const r of inventory.rows){
   api.demand(r.kind==='def'&&r.digest,'No expression for '+r.name)
   if(required[r.name])api.demand(r.digest===required[r.name],'Different domain convention')
   dict[r.name]=r.digest
 }
 return {raw:inventory.raw,terms:dict,records:jobs.map((j,i)=>{
    const symbol=expected[j.id],digest=dict[markers[i]]
    if(symbol)api.demand(required[symbol]===digest,'The recorded example differs from the certificate '+j.id+' '+digest)
    return {...j,expression:digest,known:symbol||null}
 })}
}
if(require.main===module){
 const [file,meta]=process.argv.slice(2)
 bind(file,JSON.parse(fs.readFileSync(meta))).then(r=>process.stdout.write(JSON.stringify(r))).catch(e=>{console.error(e.stack);process.exitCode=1})
}
module.exports={bind}
