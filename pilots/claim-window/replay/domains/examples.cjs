'use strict'
// Reproducible teaching examples only. The real person's own request must be retained first.
const {api,core}=require('../../work/claim-window-domains/domain.cjs')
const path=require('node:path'),fs=require('node:fs'),assert=require('node:assert/strict')
function save(name,content){
 const p=path.resolve(__dirname,name)
 if(fs.existsSync(p))assert.equal(fs.readFileSync(p,'utf8'),content)
 else fs.writeFileSync(p,content,{flag:'wx'})
}
;(async()=>{
 const questions=[]
 for(const k of ['circle','plane','space']){
  const held=await core.seal(k,'PAL teaching example. Check the returned position formula.')
  questions.push(held)
  save(k+'.request.json',api.asJson(held.spec))
  save(k+'.request.sha256',held.id+'\n')
 }
 for(const q of questions){
  const result=await core.sample(q,'circle')
  const r=await core.receipt(q,result)
  save(q.spec.domain+'.comparison.json',api.asJson(r.body))
  save(q.spec.domain+'.comparison.sha256',r.pin+'\n')
  console.log(q.spec.domain,q.id,result.delivery,result.result)
 }
})().catch(e=>{console.error(e);process.exitCode=1})
