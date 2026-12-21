'use strict'
const {api,metadata}=require('../claim-window-domains/domain.cjs')
const engine=require('./tolerance.js').makeToleranceDesk({...require('./rule.json'),extension:require('./line.json'),
 base:metadata.terms.base,reference:metadata.terms.expressions['WindowBridge.lastX']},api)
const fs=require('node:fs')
function read(file){
 if(!fs.statSync(file).isFile()||fs.statSync(file).size>180000)throw Error('Use a small local input.')
 return new TextDecoder('utf-8',{fatal:true,ignoreBOM:true}).decode(fs.readFileSync(file))
}
function input(file){
 const raw=read(file), data=JSON.parse(raw), canonical=api.asJson(data)
 if(raw!==canonical&&raw!==JSON.stringify(JSON.parse(canonical)))throw Error('Use named fields once, in sorted order, as in the example files.')
 return data
}
async function main(){
 const [action,arg,pin,rows,id]=process.argv.slice(2)
 if(action==='freeze'){
   const h=await engine.keep(input(arg))
   process.stdout.write(api.asJson(h.spec));console.error(h.id);return
 }
 if(!['read','verify'].includes(action))throw Error('Use freeze, read or verify. See the guide for inputs.')
 const held=await engine.reopen(read(arg),pin)
 let r
 if(action==='read'){
    const cases=input(rows)
    r=engine.inspect(held,cases)
    const receipt=await engine.receipt(held,r)
    process.stdout.write(api.asJson(receipt.body));console.error(receipt.pin)
 }else{
    const data=await engine.verify(held,read(rows),id)
    r=data.result;process.stdout.write(api.asJson(data))
 }
 // A numerical interpretation is conditional. The return code cannot establish the assumed model.
 if(r.status!=='within')process.exitCode=2
}
if(require.main===module)main().catch(e=>{console.error(e.message);process.exitCode=1})
module.exports={engine,api}
