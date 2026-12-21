'use strict'
const fs=require('node:fs'),path=require('node:path')
const {core,api}=require('../claim-window-domains/domain.cjs')
const {makeFormulaJobs}=require('./jobs.cjs')
const jobs=makeFormulaJobs(core,{...require('./checked.json'),extra:require('./more.json')},{...api,parser:require('./polynomial.js').makePolynomialDesk})
const read=(p,cap)=>{
  api.demand(fs.statSync(p).size<=cap,'File size limit exceeded')
  return new TextDecoder('utf-8',{fatal:true,ignoreBOM:true}).decode(fs.readFileSync(p))
}
async function main(){
 const [command,request,pin,value,id,output]=process.argv.slice(2)
 const held=await core.reopen(read(request,220000),pin)
 if(command==='create'){
    const job=await jobs.build(held,value)
    console.error(job.pin)
    process.stdout.write(job.text);return
 }
 if(command==='check'||command==='prepare'){
    const job=await jobs.readJob(held,read(value,160000),id)
    const d=job.job.detail
    if(command==='check'){
        console.log(JSON.stringify({request:pin,task:id,domain:d.domain,formula:d.input,
            calculation:d.coverage[d.domain],proofRecord:job.receipt},null,2))
        return
    }
    // The source comes only from our restricted generator, never from a returned file.
    const list=[{id:'personal',formula:d.input,region:d.domain,namespace:'Generated',degree:d.degree,
        digest:job.job.proofSource,outcome:d.coverage[d.domain].status}]
    for(const [name,data] of [['Personal.lean',job.lean],['details.json',JSON.stringify(d)],['jobs.json',JSON.stringify(list)]])
       fs.writeFileSync(path.resolve(output,name),data,{flag:'wx'})
    return
 }
 throw Error('Use create, check or prepare.')
}
if(require.main===module)main().catch(e=>{console.error(e.message);process.exitCode=1})
module.exports={jobs}
