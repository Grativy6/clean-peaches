'use strict'
const {candidate:C,T,api}=require('../../work/claim-window-candidate/inspect.cjs')
const row=(x,y,center,radius)=>({x,y,center,radius})
const A=row('4','0','0','1/100'),B=row('3','1','0','1/25')
;(async()=>{
 const out=[]
 for(const [model,x,y,rows,f] of [
   ['direct','3','1',[],'x/2'],
   ['direct','3','1',[A,B],'x/2+1/40'],
   ['line','4','1',[A],C.samples.hidden],
   ['plane','3','1',[A],C.samples.wrong],
   ['band','3','1',[A],'x/2+1/100'],
   ['plane','2','2',[A],'x/2'],
   ['band','3','1',[A],'x/2+1/100-(x-y)^2/2000'],
   ['plane','1/7','5/3',[A,A],'x/2 + (9*x/2-x^2-y^2-z^2)/101'],
   ['line','3','1',[A,row('4','0','1','0')],'x/2'],
   ['band','3','1',[A],'x/2+1/9999+(z-1)/510'],
   ['band','3','1',[A],'x/2+(x+z-3)^2/2000'],
   ['band','3','1',[A],'x/2-(2*z-1)^2/1000']
 ]){
   const h=await T.keep({model,x,y,delta:'0.04',previous:null,purpose:'Control',...(T.usesEnds(model)?{eta:'0.01'}:{})})
   const result=T.inspect(h,rows),c=await C.audit(h,result,f)
   out.push({spec:h.spec,comparison:result,job:c.data})
 }
 process.stdout.write(api.asJson(out))
})().catch(e=>{console.error(e);process.exitCode=1})
