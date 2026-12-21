'use strict'
const fs=require('node:fs'),path=require('node:path')
const reader=require('../claim-window-requests/reader.js')
const {compareScope}=require('../claim-window-meaning/meaning.js')
const {domainDesk}=require('./domains.js')
const json=p=>JSON.parse(fs.readFileSync(path.resolve(__dirname,p),'utf8'))
const api={...reader,compareScope}
const metadata=json('./certificates.json')
const root={request:json('../claim-window-requests/PAL-v2.request.json'),kept:'6189e52c35e09748fa7c202da170047d8a0e733b050e73ceab274b3a85b90420',cases:json('../claim-window-meaning/exhibits.json')}
const core=domainDesk(root,json('../claim-window-meaning/rules.json'),metadata,json('./circle.json'),api)
const read=path=>new TextDecoder('utf-8',{fatal:true,ignoreBOM:true}).decode(fs.readFileSync(path))
async function check(){
 const [op,file,pin,other,id,input]=process.argv.slice(2)
 await core.ready
 if(op==='freeze'){
   const q=await core.seal(file,pin||'')
   console.error(q.id)
   process.stdout.write(reader.asJson(q.spec))
   return
 }
 if(!['compare','example','verify'].includes(op))throw Error('Choose freeze, compare, example or verify. See README.md for the argument order.')
 const q=await core.reopen(read(file),pin)
 const raw=f=>core.readFile(q,fs.readFileSync(f))
 if(op==='verify'){
   const res=await core.verifyReceipt(q,read(other),id,input?await raw(input):null)
   console.log(reader.asJson(res))
   if(res.report.result!=='covered')process.exitCode=2
   return
 }
 const result=op==='example'?await core.sample(q,other):await raw(other)
 const receipt=await core.receipt(q,result)
 console.error(receipt.pin)
 process.stdout.write(reader.asJson(receipt.body))
 if(result.result!=='covered')process.exitCode=2
}
if(require.main===module)check().catch(e=>{console.error(e.message);process.exitCode=1})
module.exports={core,metadata,root,api}
