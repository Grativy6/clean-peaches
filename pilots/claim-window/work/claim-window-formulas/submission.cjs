'use strict'
const fs=require('node:fs')
const {core}=require('../claim-window-domains/domain.cjs')
;(async()=>{
 const [raw,request,pin]=process.argv.slice(2)
 const held=await core.reopen(fs.readFileSync(request,'utf8'),pin)
 process.stdout.write(JSON.stringify(await core.readFile(held,fs.readFileSync(raw))))
})().catch(e=>{console.error(e.message);process.exitCode=1})
