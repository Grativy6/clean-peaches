'use strict'
const assert=require('node:assert/strict')
const {engine:E,api}=require('../../work/claim-window-tolerance/reader.cjs')
const make=(model='plane',x='3',y='1',delta='0.04')=>E.keep({model,x,y,delta,purpose:'One named input',previous:null})
const row=(x='4',y='0',center='0',radius='0.02')=>({x,y,center,radius})
const hash=s=>api.sha(Buffer.from(s))
async function tests(){
 const a=await make(),b=await make('direct')
 const one=[row()],enough=[...one,row('13/4','1','0','9/200')]
 const v=E.inspect(a,one)
 assert.equal(v.status,'mixed')
 assert.equal(v.price,'1/20')
 assert.deepEqual(v.interval,['-1/20','1/20'])
 assert.equal(v.failExample.within,false);assert.equal(v.passExample.within,true)
 assert.equal(E.inspect(a,enough).status,'within')
 assert.equal(E.inspect(a,enough).price,'1/25')
 assert.equal(E.inspect(a,[row('4','0','0.019','0.001')]).status,'outside')
 assert.equal(E.inspect(a,[...one,row('4.0','-0','1','0')]).status,'inconsistent')
 assert.equal(E.inspect(a,[row('2','2','0.001','0')]).status,'inconsistent')
 assert.equal(E.inspect(a,[]).status,'unbounded')
 assert.equal(E.inspect(await make('plane','2','2','0'),[]).status,'within')
 assert.equal(E.inspect(b,one).status,'unbounded')
 assert.equal(E.inspect(b,[row('3.0','1','0','1/25')]).status,'within')
 assert.equal(E.inspect(b,[row('4','0','1','0'),row('4','0','2','0')]).status,'inconsistent')
 assert.equal(E.inspect(a,[row('5','0','7/200','0')]).interval[0],'-1/40')
 assert.deepEqual(E.inspect(a,[row('4','0','0.016','0')]).interval,['1/25','1/25'])
 assert.equal(E.inspect(a,[row('4','0','0.0160000000000001','0')]).status,'outside')
 assert.equal(E.inspect(a,[row('4','0','-0.016','0')]).status,'within')
 for(const invalid of [' ','1e-5','1/0','<hello>','∞','-1','',0,null,NaN]){
   await assert.rejects(make('plane','3','1',invalid))
   assert.throws(()=>E.inspect(a,[row('4','0','0',invalid)]))
 }
 await assert.rejects(make('other'))
 assert.throws(()=>E.inspect(a,Array(13).fill(row())))
 assert.throws(()=>E.inspect(a,[{...row(),price:'0'}]))
 const narrower=(model='line',x='3',y='1',eta='0.01')=>E.keep({model,x,y,delta:'0.04',eta,purpose:'Shorter receipt',previous:null})
 const line=await narrower(),band=await narrower('band'),small=[row('4','0','0','0.01')]
 const d=E.inspect(line,small),f=E.inspect(band,small)
 assert.notEqual(line.id,band.id)
 assert.deepEqual(d.interval,f.interval)
 assert.deepEqual(d.interval,['-41/900','41/900'])
 assert.equal(d.failExample.returned,'1391/900')
 assert.equal(d.chord.maxEta,'27/3700')
 assert.equal(E.inspect(await narrower('line','3','1','27/3700'),small).status,'within')
 assert.equal(E.inspect(await narrower('band','3','1','270001/37000000'),small).status,'mixed')
 assert.equal(E.inspect(await narrower('line','4','0'),small).chord.maxEta,null)
 assert.equal(E.inspect(await narrower('line','4','1'),small).status,'unbounded')
 assert.equal(E.inspect(line,small.concat(row('4','0','0','1/200'))).price,'119/3600')
 assert.equal(E.inspect(band,one).chord.fixedTooLarge,true)
 assert.equal(E.inspect(line,[...small,row('4','0','1','0')]).status,'inconsistent')
 assert.throws(()=>E.inspect(line,[]))
 assert.throws(()=>E.inspect(band,[row('2','2')]))
 await assert.rejects(narrower('line','3','1','-1'))
 await assert.rejects(narrower('band','4','1'))
 const compare=await E.receipt(line,d,'accept','For this line alone.')
 await assert.rejects(E.verify(band,api.asJson(compare.body),compare.pin))
 assert.deepEqual((await E.verify(line,api.asJson(compare.body),compare.pin)).result,d)
 console.error('PASS two endpoints vs full circle, 27/3700 exact boundary, unbounded away, conflicts, same interval different requests')
 const json=api.asJson(a.spec)
 const reopened=await E.reopen(json,a.id)
 assert.deepEqual(reopened,a)
 await assert.rejects(E.reopen(json,b.id))
 const fake=structuredClone(a.spec);fake.target.factor='0'
 await assert.rejects(E.reopen(api.asJson(fake),await hash(api.asJson(fake))))
 await assert.rejects(E.receipt(a,structuredClone(v)))
 await assert.rejects(E.receipt(b,v))
 const rec=await E.receipt(a,v,'more','A different measurement.\r\nKeep this one too.')
 const saved=api.asJson(rec.body)
 assert.deepEqual((await E.verify(reopened,saved,rec.pin)).result,v)
 await assert.rejects(E.verify(b,saved,rec.pin))
 for(const edit of [o=>o.result.status='within',o=>o.result.price='0',o=>o.result.observed[0].rate='0',o=>o.spec.delta='10']){
   const c=JSON.parse(saved);edit(c);const msg=api.asJson(c)
   await assert.rejects(E.verify(a,msg,await hash(msg)))
 }
 console.error('PASS five decisions, exact boundary including 16 decimal places, omitted evidence, repeated input, sign reversal, invalid fields, altered results and wrong request')
 if(process.argv.includes('--cases')){
   let z=18771
   function pick(n){z=(Math.imul(z,1664525)+1013904223)>>>0;return z%n}
   for(let i=0;i<600;i++){
     let num=pick(65)-20,model=i%2?'band':'line',off=model==='line'&&i%6===0
     const h=await narrower(model,num+'/4',(16-num+(off?1:0))+'/4',pick(20)+'/500')
     let m=pick(31)-15,e=pick(9)
     const cases=[row('4','0',m+'/500',e+'/500')]
     if(i%4===1||i%5===0)cases.push(row('4.0','-0',(pick(29)-14)+'/500',pick(6)+'/500'))
     console.log(JSON.stringify({request:h.spec,result:E.inspect(h,cases)}))
   }
   for(let i=0;i<850;i++){
     const model=pick(5)===0?'direct':'plane'
     const x=String(pick(7)-2),y=String(pick(6)-1),h=await make(model,x,y,pick(17)+'/200')
     const n=pick(8),rows=[]
     for(let j=0;j<n;j++){
       let [a,b]=[[x,y],['4','0'],['2','2'],['5','0'],['13/4','1'],[String(pick(9)-3),String(pick(9)-4)]][pick(6)]
       rows.push(row(a,b,(pick(17)-8)+'/200',pick(12)+'/200'))
     }
     console.log(JSON.stringify({request:h.spec,result:E.inspect(h,rows)}))
   }
 }
}
tests().catch(e=>{console.error(e.stack);process.exitCode=1})
