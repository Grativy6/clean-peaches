'use strict'
const fs=require('node:fs')
const {api,engine:T}=require('../claim-window-tolerance/reader.cjs')
const P=require('./project.cjs').makePolynomialDesk(),chart=require('./chart.json')
const candidate=require('./candidate.js').candidateDesk(T,P,chart,api)
module.exports={T,P,api,candidate}
async function main(){
 const [action,a,id,b,pin,c,extra]=process.argv.slice(2)
 if(!['check','verify'].includes(action))throw Error('Use check or verify with already saved input files.')
 function read(f,max=200000){
   const s=fs.statSync(f)
   if(!s.isFile()||s.size>max)throw Error('Choose a small named file.')
   return new TextDecoder('utf-8',{fatal:true,ignoreBOM:true}).decode(fs.readFileSync(f))
 }
 const h=await T.reopen(read(a),id),v=await T.verify(h,read(b),pin)
 const r=action==='verify'?await candidate.reopen(h,v.result,read(c,800000),extra):await candidate.audit(h,v.result,read(c,1200))
 process.stdout.write(r.raw)
 console.error(r.pin)
 if(r.data.admissible!=='holds'||!r.data.atTarget)process.exitCode=2
}
if(require.main===module)main().catch(e=>{console.error(e.message);process.exitCode=1})
