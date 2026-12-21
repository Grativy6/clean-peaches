// Extract exact declaration shapes from the Lean export that carried the rules.
'use strict'
const {readFileSync:read}=require('node:fs')
const {resolve}=require('node:path')
const {inspectLean,demand,sha}=require('../claim-window-requests/reader.js')
const {shapes}=require('./meaning.js')
async function collect(file,expected){
 const base=read(resolve(__dirname,'../claim-window-requests/PAL-v2.request.json'))
 demand(await sha(base)===expected,'Request pin')
 const req=JSON.parse(base)
 const names=Object.keys(shapes)
 const targets=names.map(s=>({name:'WindowBridge.Meaning.'+s,kind:shapes[s].kind}))
 const inv=await inspectLean(read(file),targets,true)
 demand(inv.lean===req.lean&&inv.axioms.every(a=>req.allowedAxioms.includes(a)),'Imports or axiom declarations')
 const rules={}
 names.forEach((s,i)=>{
   const t=inv.rows[i]
   demand(t.digest&&t.kind===targets[i].kind,'Missing rule definition '+s)
   rules[s]=t.digest
 })
 for(const s of ['Original','OriginalX'])demand(req.targets.find(t=>t.name===shapes[s].name).digest===rules[s],s+' anchor')
 demand(new Set(Object.values(rules)).size===names.length,'Ambiguous rewrite key')
 return {request:expected,export:inv.raw,lean:inv.lean,allowed:inv.axioms,rules}
}
if(require.main===module)collect(...process.argv.slice(2)).then(o=>console.log(JSON.stringify(o))).catch(e=>{console.error(e);process.exitCode=1})
module.exports={collect}
