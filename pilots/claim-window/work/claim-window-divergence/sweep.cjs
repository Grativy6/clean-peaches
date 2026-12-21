'use strict'
const fs=require('node:fs'),{live,api,desk}=require('../claim-window-runtime/run.cjs')
const native=require('./native-stages.json'),probe=require('./probe.json')
const t=require('./trace.js').traceTurns({native,probe},api)
async function run(){
 const b=await live.execute(await desk.seal('circle'),live.builtIn('pal'))
 const data=await t.compare(b.body)
 const first=data.filter(r=>r.first.length)
 console.log('Records',data.length,'first',first.length,'visible',data.filter(r=>r.visible.length).length)
 console.log(first.map(d=>[d.law.substring(5),d.first.join('+'),d.visible.map(k=>'xyzX'[k]).join('')||'none'].join(' ')).join(' | '))
 return data
}
if(require.main===module)run().then(r=>{if(process.argv[2]==='--write')fs.writeFileSync('measured.json',JSON.stringify(r)+'\n',{flag:'wx'})}).catch(e=>{console.error(e);process.exitCode=1})
module.exports={run}
