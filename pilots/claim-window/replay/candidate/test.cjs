'use strict'
const {candidate:C,T,api}=require('../../work/claim-window-candidate/inspect.cjs')
const A=require('node:assert/strict')
const keep=(model='band',eta='0.01',x='3',y='1',purpose='One target')=>T.keep({model,x,y,delta:'0.04',previous:null,purpose,...(T.usesEnds(model)?{eta}:{})})
const row=(x='4',y='0',center='0',radius='0.01')=>({x,y,center,radius})
async function main(){
 const q=await keep(),r=T.inspect(q,[row()])
 const sample=k=>C.audit(q,r,C.samples[k])
 const leak=await sample('hiddenGap'),good=await sample('justEnough')
 A.equal(leak.data.admissible,'fails')
 A.equal(leak.data.target.error,'1/900')
 A.equal(leak.data.region.witness.error,'1681/152100')
 A.equal(leak.data.probes.filter(o=>o.error==='1/100').length,2)
 A.equal(good.data.region.status,'holds')
 A.equal(good.data.admissible,'holds')
 A.equal(good.data.atTarget,true)
 A.ok(good.data.region.records.some(o=>o.square.length===3))
 A.equal((await sample('maximum')).data.atTarget,false)
 A.equal((await sample('maximum')).data.admissible,'holds')
 A.equal((await sample('hiddenDegree')).data.degreeCondition,'fails')
 A.equal((await sample('onplane')).data.planeDegree,0)
 A.equal((await sample('onplane')).data.degree,4)
 A.equal((await sample('wrong')).data.fitsRows,false)
 A.equal((await sample('hidden')).data.atTarget,true)
 A.equal((await sample('hidden')).data.admissible,'fails')
 A.deepEqual(await C.reopen(q,r,good.raw,good.pin),good)
 const line=await keep('line')
 await A.rejects(C.reopen(line,T.inspect(line,[row()]),good.raw,good.pin))
 await A.rejects(C.reopen(q,T.inspect(q,[row('4','0','0','1/1000')]),good.raw,good.pin))
 await A.rejects(C.reopen(q,r,good.raw,leak.pin))
 await A.rejects(C.audit(q,structuredClone(r),'x/2'))
 for(const change of [o=>o.formula='x/2',o=>o.admissible='fails',o=>o.region.records[0].tree='I',o=>o.target.got='-1',o=>o.atTarget=false]){
   const edited=JSON.parse(good.raw);change(edited)
   const s=api.asJson(edited)
   await A.rejects(C.reopen(q,r,s,await api.sha(Buffer.from(s))))
 }
 for(const f of ['','x/0','x^5','z.value','sin(x)','x;y','x/2 + arbitrary','1/(-1)','0.25*x','x^200','4'.repeat(400)])await A.rejects(C.audit(q,r,f))
 console.error('PASS target versus assumptions, all five vs whole circle, plane reduction, witnesses, edited calculation and changed request.')
 if(!process.argv.includes('--cases'))return
 const run=async(q,r,f)=>{
    const c=await C.audit(q,r,f)
    console.log(JSON.stringify({spec:q.spec,comparison:r,job:c.data}))
 }
 for(const m of ['band','plane','direct','line']){
    const h=await keep(m)
    for(const f of Object.values(C.samples))await run(h,T.inspect(h,[row()]),f)
 }
 let seed=6281
 const choose=b=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed%b}
 const expr=()=>['1','x','y','z','x^2','x*y','y*z','z^2','x*z','y^2'].map(t=>'('+String(choose(21)-10)+'*'+t+')').join('+')
 for(let i=0;i<600;i++){
    const model=['direct','plane','line','band','band','band','band','band'][i%8]
    const h=await keep(model,choose(70)+'/1000'),rows=[row('4','0',(choose(9)-4)+'/100',choose(15)+'/100')]
    if(i%13===0)rows.push(row('4','0','1/200','0'))
    if(!T.usesEnds(model))rows.push(row('3','1','0','1/100'))
    const f='x/2 + ('+expr()+')/'+[2500,5000,12000,23000,150000][i%5]
    await run(h,T.inspect(h,rows),f)
 }
 for(let i=0;i<60;i++){
    // Exact tangent cases. Several require peeling a repeated irrational zero.
    const h=await keep('band','1/100')
    const f='x/2+1/100-('+String(choose(6))+'*x+'+String(choose(6))+'*y+'+String(choose(6))+'*z-'+choose(19)+')^2/250000'
    await run(h,T.inspect(h,[row()]),f)
 }
}
main().catch(e=>{console.error(e);process.exitCode=1})
