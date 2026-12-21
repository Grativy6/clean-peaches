'use strict'
const fs=require('node:fs'),path=require('node:path')
const {desk,live,api}=require('../claim-window-runtime/run.cjs')
const traceTurns=require('./trace.js').traceTurns
const meta={probe:require('./probe.json'),native:require('./native-stages.json'),proof:require('./intervals.json'),
            bounds:require('./bounds.json'),shared:require('./shared.json'),requested:require('./requested.json'),pins:require('./pins.json')}
const engine=traceTurns(meta,api)
function read(p,n){
 const file=fs.statSync(p)
 if(!file.isFile()||file.size>n)throw Error('File size is not supported.')
 return fs.readFileSync(p)
}
const raw=(p,max=200000)=>new TextDecoder('utf-8',{fatal:true,ignoreBOM:true}).decode(read(p,max))
async function main(){
 const [op,file,pin,target,record,id]=process.argv.slice(2)
 if(!['run','verify'].includes(op)||!target||process.argv.length!==(op==='verify'?8:6))throw Error('Use run REQUEST PIN PROGRAM or verify REQUEST PIN PROGRAM TRACE TRACE_PIN.')
 const h=await desk.reopen(raw(file),pin)
 const program=target==='@pal'?live.builtIn('pal'):read(target,600000)
 const source=await live.select(program)
 if(source.identity.key!=='pal')throw Error('Trace needs the pinned room.')
 const r=await live.execute(h,program)
 const c=op==='run'?await engine.diagnose(r):await engine.replay(r,raw(record),id)
 if(op==='run')process.stdout.write(c.raw)
 console.error(c.pin)
 console.error(JSON.stringify(c.body.summary))
}
if(require.main===module)main().catch(e=>{console.error(e.message);process.exitCode=1})
module.exports={engine,live,desk,api,meta,traceTurns}
