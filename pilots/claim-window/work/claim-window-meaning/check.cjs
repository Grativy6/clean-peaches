'use strict'
const fs=require('node:fs'),path=require('node:path')
const {inspectLean,compareLean,demand,sha,asJson}=require('../claim-window-requests/reader.js')
const {compareScope}=require('./meaning.js')
const data=p=>fs.readFileSync(path.resolve(__dirname,p))
const read=p=>JSON.parse(data(p))
const pin='6189e52c35e09748fa7c202da170047d8a0e733b050e73ceab274b3a85b90420'
async function check(file,held){
  const bytes=data('../claim-window-requests/PAL-v2.request.json')
  demand(held===pin&&await sha(bytes)===pin,'Use the PAL-v2 fingerprint kept by the requester.')
  const req=JSON.parse(bytes),rules=read('./rules.json')
  demand(rules.pin===pin&&rules.source===await sha(data('./Meaning.lean')),'Rule source or anchor changed.')
  const obs=await inspectLean(fs.readFileSync(file),req.targets)
  const structural=compareLean(req,obs),scope=compareScope(req,obs,structural,rules)
  const examples=read('./exhibits.json')
  const record=Object.values(examples).find(t=>t.observed.raw===obs.raw)
  if(record)demand(JSON.stringify(record.observed)===JSON.stringify(obs),'Observation drift')
  return {format:'claim-window.lean-comparison/2',request:pin,delivery:obs.raw,
    recordedReplays:record?{leanchecker:record.leanchecker,lean4lean:record.lean4lean}:null,
    reportedLean:obs.lean,declaredAxioms:obs.axioms,comparison:structural,meaning:scope}
}
if(require.main===module)check(...process.argv.slice(2)).then(result=>{
 process.stdout.write(asJson(result))
 // Success here concerns the stated scope only.
 if(!result.meaning.covered)process.exitCode=2
}).catch(e=>{console.error(e.message);process.exitCode=1})
module.exports={check}
