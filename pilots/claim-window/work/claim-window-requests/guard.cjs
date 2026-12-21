'use strict'
const {readFileSync:read}=require('node:fs')
const {inspectLean,compareLean,hashOf,asJson,demand,sha}=require('./reader.js')

async function main(){
  const [op,path,anchor,pin]=process.argv.slice(2)
  if(op==='freeze'){
    const catalog=JSON.parse(read(__dirname+'/catalog.json'))
    const data=await inspectLean(read(path),catalog,true)
    const targets=catalog.map((t,i)=>{
      const r=data.rows[i]
      demand(r.digest&&t.kind===r.kind,'Missing template for '+t.name)
      return {...t,digest:r.digest}
    })
    const files={}
    for(const k of ['Front','Projection','Still','CollisionRing','WindowBridge']){
      files[k+'.lean']=await sha(read(__dirname+'/request/'+k+'.lean'))
    }
    const req={format:'claim-window.lean-request/2',
      question:'In PAL Room 00, prove the exact squared distance between the two velocity choices at depth +1. Keep all 55 promises and the definitions we agreed on.',
      requirement:'dist other blueOut ^ 2 = 81/8',provenance:'Reconstructed PAL exercise. The original submission was already known.',
      lean:data.lean,mathlib:'31ce06eaadf4a200c0e1407c5f10953cf606b8f8',allowedAxioms:data.axioms,files,targets}
    console.error('Frozen',await hashOf(req),data.axioms)
    process.stdout.write(asJson(req))
  }else if(op==='check'){
    const bytes=read(anchor)
    demand(pin&&await sha(bytes)===pin,'Supply the request fingerprint kept before the work.')
    const req=JSON.parse(bytes)
    demand(req.format==='claim-window.lean-request/2','Unexpected request revision.')
    const observed=await inspectLean(read(path),req.targets)
    const report=compareLean(req,observed)
    process.stdout.write(asJson({request:pin,observed,report}))
    if(!report.matches)process.exitCode=2
  }else throw Error('Use freeze SPEC.ndjson or check DELIVERY.ndjson REQUEST.json REQUEST_SHA256.')
}
main().catch(err=>{console.error(err);process.exitCode=1})
