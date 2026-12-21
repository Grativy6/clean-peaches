'use strict'
const fs=require('node:fs')
const {core:desk,api}=require('../claim-window-domains/domain.cjs')
const {readStraight}=require('./straight.js')
const record={programs:require('./programs.json'),proof:require('./eight.json')}
const live=require('./execution.js').makeRunDesk(record,api,desk,readStraight)
function read(name,limit){
 if(!fs.statSync(name).isFile()||fs.statSync(name).size>limit)throw Error('Unsupported file size.')
 return fs.readFileSync(name)
}
const text=(b)=>new TextDecoder('utf-8',{fatal:true,ignoreBOM:true}).decode(b)
const take=src=>src.startsWith('@')?live.builtIn(src.slice(1)):read(src,600000)
async function main(args){
 let trace=null
 if(args.length>=6&&args.at(-2)==='--trace'){
   trace=text(read(args.at(-1),262144))
   args=args.slice(0,-2)
 }
 const [op,req,pin,src,report,stamp]=args
 if(!((op==='verify'&&args.length===6)||(op==='run'&&args.length===4)))throw Error('Use run REQUEST PIN PROGRAM or verify REQUEST PIN PROGRAM RUN RUN_PIN')
 const h=await desk.reopen(text(read(req,220000)),pin)
 const bytes=take(src)
 const r=op==='run'?await live.execute(h,bytes,undefined,trace):await live.verify(h,bytes,text(read(report,1500000)),stamp,undefined,trace)
 if(op==='run')process.stdout.write(r.raw)
 console.error(r.pin)
 console.error(r.body.status,JSON.stringify(r.body.totals))
 if(r.body.status==='counterexample')process.exitCode=2
 else if(r.body.status!=='covered')process.exitCode=3
}
module.exports={live,api,desk,record}
if(require.main===module)main(process.argv.slice(2)).catch(e=>{console.error(e.message);process.exitCode=1})
