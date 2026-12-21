'use strict'
// Signed position errors. Every decision uses reduced fractions. Only drawings round.
function makeToleranceDesk(rule,api){
 const {sha,asJson,demand}=api
 const hash=raw=>sha(new TextEncoder().encode(raw))
 const sealed=new WeakSet(),evaluated=new WeakSet()
 const q=(n,d=1n)=>{
    demand(d!==0n,'Zero denominator.')
    if(d<0n){n=-n;d=-d}
    if(n===0n)return [0n,1n]
    let x=n<0n?-n:n,y=d
    while(y)[x,y]=[y,x%y]
    return [n/x,d/x]
 }
 const Z=q(0n),add=(a,b)=>q(a[0]*b[1]+a[1]*b[0],a[1]*b[1])
 const neg=a=>[-a[0],a[1]],sub=(a,b)=>add(a,neg(b))
 const mul=(a,b)=>q(a[0]*b[0],a[1]*b[1]),div=(a,b)=>q(a[0]*b[1],a[1]*b[0])
 const abs=a=>a[0]<0n?neg(a):a,eq=(a,b)=>a[0]===b[0]&&a[1]===b[1]
 const gt=(a,b)=>a[0]*b[1]>b[0]*a[1],hi=(a,b)=>gt(a,b)?a:b,lo=(a,b)=>gt(a,b)?b:a
 const str=a=>a[1]===1n?String(a[0]):a[0]+'/'+String(a[1])
 const parse=(s,k,built=false)=>{
   demand(typeof s==='string'&&s.length>0&&s.length<=(built?2048:30)&&s===s.trim()&&/^[+-]?[0-9]+(?:\.[0-9]+|\/[1-9][0-9]*)?$/.test(s),k+' must be a signed integer, decimal or fraction with positive denominator.')
   const [a,b]=s.split('/')
   if(b)return q(BigInt(a),BigInt(b))
   const [whole,tail='']=s.split('.')
   return q(BigInt(whole+tail),10n**BigInt(tail.length))
 }
 function finiteDecimal(s){
   const a=parse(s,'result',true)
   let d=a[1],i=0
   while(d%2n===0n)d/=2n
   while(d%5n===0n)d/=5n
   if(d!==1n)return str(a)
   let n=abs(a)[0],den=a[1]
   while(n%den!==0n&&i<=10){n*=10n;i++}
   if(i>10)return str(a)
   const digits=String(n/den).padStart(i+1,'0')
   return (a[0]<0n?'-':'')+(i?digits.slice(0,-i)+'.'+digits.slice(-i):digits)
 }
 function point(x,y){
   const a=parse(x,'x'),b=parse(y,'y'),c=sub(q(9n),mul(q(2n),add(a,b)))
   const value=div(a,q(2n))
   const factor=sub(mul(q(9n),value),add(add(mul(a,a),mul(b,b)),mul(c,c)))
   return {xyz:[a,b,c].map(str),reference:str(value),factor:str(factor)}
 }
 const freeze=o=>{for(const x of Object.values(o))if(x&&typeof x==='object')freeze(x);return Object.freeze(o)}
 const text=(t,max)=>typeof t==='string'&&t.length<=max&&!/[\u0000-\u0008\u000b\u000c\u000e-\u001f\u202a-\u202e\u2066-\u2069]/u.test(t)
 function fields(v,shape){
   demand(v&&typeof v==='object'&&!Array.isArray(v)&&Object.keys(v).sort().join('|')===shape.split(' ').sort().join('|'),'Unexpected, duplicate or missing fields.')
 }
 const digest=s=>typeof s==='string'&&/^[a-f0-9]{64}$/.test(s)
 function parseFile(s,id){
    demand(text(s,180000)&&digest(id),'Choose a small saved file and its separately kept 64-character fingerprint.')
    const data=JSON.parse(s)
    demand(s===asJson(data),'Formatting, duplicate fields or bytes changed.')
    return data
 }
 const assurance='Accepted absolute error means |returned x-position minus x/2| at most the selected tolerance in metres. Signed readings use the same units and one fixed function.'
 const models={
   direct:'Only measurements at the same input can constrain the requested value. The error function can otherwise vary freely.',
   plane:'Assume exact agreement on the frozen PAL circle and a single quadratic error of total degree at most two throughout the plane.',
   band:'One quadratic error on the plane. The stated allowance applies everywhere on the PAL circle.',
   line:'One quadratic error on the plane. The stated allowance applies only at (2, 2, 1) and (17/4, −1/4, 1).'
 }
 // Source A = (4,0,1). Blue = (2,2,1), Other = (17/4,-1/4,1).
 // The interval contains the values of a single function on the line,
 // projected to ONE requested point. Two intervals are not independent.
 function chord(h,observed,out,l,u){
   const r=h.spec,k=parse(r.eta,'Error allowance'),limit=parse(r.limit,'Tolerance',true)
   const [x,_,z]=r.target.xyz.map(s=>parse(s,'velocity',true))
   const half=q(1n,2n),m=mul(half,add(l,u)),eps=mul(half,sub(u,l))
   const vals=[sub(x,q(4n)),sub(mul(q(4n),x),q(17n)),sub(x,q(2n))]
   const a=div(mul(vals[0],vals[1]),q(18n)),b=mul(q(16n,9n),mul(vals[2],vals[0])),s=mul(neg(half),mul(vals[2],vals[1]))
   const on=eq(z,q(1n)),scale=add(abs(a),abs(b)),zero=on?mul(s,m):null
   const radS=mul(abs(s),eps),radE=mul(scale,k),width=add(radS,radE)
   const budget=on?sub(sub(limit,abs(zero)),radS):null
   const ratio=on&&scale[0]!==0n&&!gt(Z,budget)?div(budget,scale):null
   out.chord={on,eta:str(k),point:on?[str(a),str(b),str(s)]:null,
     contribution:on?[str(radE),str(radS)]:null,
     maxEta:ratio?str(ratio):null,fixedTooLarge:on&&gt(Z,budget)}
   out.targetRate=on?str(s):null
   const sign=w=>w[0]<0n?q(-1n):q(1n)
   const value=(e,f,g,t)=>{
      // Room A's bounded quadratic extension plus a line-invisible tilt.
      const T=div(mul(sub(sub(q(27n),mul(q(8n),x)),mul(q(2n),z)),add(q(7n),mul(q(2n),z))),q(81n))
      const rate=parse(r.target.factor,'factor',true)
      const adjust=sub(g,div(add(e,mul(q(8n),f)),q(9n)))
      return add(add(mul(half,add(e,f)),mul(half,mul(sub(e,f),T))),add(mul(adjust,rate),mul(t,sub(z,q(1n)))))
   }
   const example=v=>{
      const t=on&&width[0]!==0n?div(sub(v,zero),width):Z
      demand(!gt(abs(t),q(1n)),'Requested value outside the attainable interval.')
      const e=mul(sign(a),mul(k,t)),f=mul(sign(b),mul(k,t)),g=add(m,mul(sign(s),mul(eps,t)))
      const slope=on?Z:div(sub(v,value(e,f,g,Z)),sub(z,q(1n)))
      demand(on||r.model==='line','A full circle bound must stay in force.')
      demand(eq(value(e,f,g,slope),v)&&!gt(l,g)&&!gt(g,u),'Reconstructed quadratic failed.')
      return {targetError:str(v),returned:str(add(parse(r.target.reference,'position',true),v)),within:!gt(abs(v),limit),
        ends:[str(e),str(f)],sourceError:str(g),tilt:str(slope),rowValues:observed.map(()=>str(g))}
   }
   return {example,low:on?sub(zero,width):null,high:on?add(zero,width):null}
 }
 const usesEnds=model=>model==='line'||model==='band'
 async function keep(draft){
    const chordModel=usesEnds(draft.model)
    fields(draft,'model x y delta purpose previous'+(chordModel?' eta':''))
    const {model,x,y,delta,purpose,previous}=draft
    demand(Object.hasOwn(models,model)&&typeof model==='string','Choose the evidence assumption before work.')
    demand(text(purpose,1200)&&(!previous&&previous===null||digest(previous)),'Check the purpose or predecessor.')
    const radius=parse(delta,'Tolerance')
    demand(radius[0]>=0n,'The tolerance must be nonnegative.')
    const spec={format:'claim-window.tolerance-request/1',model,assumption:models[model],
      question:assurance,x,y,delta,purpose,previous,target:point(x,y),limit:str(radius),
      base:rule.base,reference:rule.reference,proof:rule.replay.raw}
    if(chordModel){
       const eta=parse(draft.eta,'Circle or endpoint allowance')
       demand(!gt(Z,eta),'Choose a nonnegative allowance.')
       demand(model!=='band'||spec.target.xyz[2]==='1','The whole-circle band rule here is for depth 1. Use x + y = 4. Other depths require a different argument.')
       spec.eta=draft.eta
       spec.allowance=str(eta)
       spec.traceRule=rule.extension.replay.raw
       spec.source='Error readings at A = (4, 0, 1) only. Use one or more signed bands.'
    }
    const out=freeze({id:await hash(asJson(spec)),spec})
    sealed.add(out)
    return out
 }
 async function reopen(raw,pin){
    const s=parseFile(raw,pin)
    demand(await hash(raw)===pin,'A different tolerance request was selected.')
    const a=await keep({model:s.model,x:s.x,y:s.y,delta:s.delta,purpose:s.purpose,previous:s.previous,...(usesEnds(s.model)?{eta:s.eta}:{})})
    demand(raw===asJson(a.spec)&&pin===a.id,'The request does not reproduce under this rule.')
    return a
 }
 function inspect(h,rows){
    demand(sealed.has(h),'Reopen or freeze your request.')
    demand(Array.isArray(rows)&&rows.length<=12,'Use at most twelve measurements.')
    const r=h.spec,model=r.model,limit=parse(r.limit,'limit',true),target=r.target
    const lines=[],groups=new Map(),source=target.xyz.join(',')
    const ends=usesEnds(model)
    if(ends)demand(rows.length>0,'Supply at least one reading at A = (4, 0, 1).')
    const variable=model==='plane'?'E':ends?'4,0,1':source
    let conflict=null
    const num=s=>parse(s,'computed value',true)
    function group(k){
      if(!groups.has(k))groups.set(k,{l:null,u:null,low:null,high:null})
      return groups.get(k)
    }
    const active=group(variable)
    for(let i=0;i<rows.length;i++){
       const v=rows[i]
       fields(v,'x y center radius')
       const missing='Reading '+(i+1)+' · '
       const c=parse(v.center,missing+'signed error'),rad=parse(v.radius,missing+'radius')
       demand(rad[0]>=0n,missing+'a radius must be nonnegative.')
       const p=point(v.x,v.y),key=model==='plane'?variable:p.xyz.join(',')
       if(ends)demand(key===variable,missing+'only A = (4, 0, 1) is available in this model.')
       const unit=key===variable,rate=model==='plane'?num(p.factor):q(1n)
       const lower=sub(c,rad),upper=add(c,rad),k=i+1
       const row={index:k,input:{x:v.x,y:v.y,center:v.center,radius:v.radius},position:p.xyz,
          contributes:unit&&rate[0]!==0n,rate:str(rate),signed:[str(lower),str(upper)],converted:null}
       lines.push(row)
       if(rate[0]===0n){
          if(gt(lower,Z)||gt(Z,upper))conflict=conflict||{rows:[k],explanation:'This input forces zero error while the reading excludes zero.'}
          continue
       }
       const first=div(lower,rate),last=div(upper,rate)
       const a=lo(first,last),b=hi(first,last),g=group(key)
       row.converted=[str(a),str(b)]
       if(!g.l||gt(a,g.l)){g.l=a;g.low=k}
       if(!g.u||gt(g.u,b)){g.u=b;g.high=k}
       if(gt(g.l,g.u))conflict=conflict||{rows:[g.low,g.high],explanation:'The lower bound '+str(g.l)+' exceeds the upper bound '+str(g.u)+' for the same unknown.'}
    }
    const k=model==='plane'?num(target.factor):q(1n)
    const out={format:'claim-window.tolerance-result/1',request:h.id,observed:lines,model,
      required:target.xyz,limit:r.limit,conflict,targetRate:str(k),endpoints:null,interval:null,sourceRange:null,price:null,passExample:null,failExample:null}
    function finish(status){const c=freeze({...out,status});evaluated.add(c);return c}
    if(conflict)return finish('inconsistent')
    const {l,u,low,high}=active
    if(l){out.sourceRange=[str(l),str(u)];out.endpoints={lower:low,upper:high}}
    function plainExample(y){
       const e=k[0]!==0n?div(y,k):l||Z
       const modelValues={}
       if(model==='direct'){
          for(const [key,g] of groups)modelValues[key]=key===variable?str(y):str(g.l||Z)
       }
       const values=lines.map(line=>model==='plane'?mul(num(line.rate),e):num(modelValues[line.position.join(',')]))
       demand(values.every((v,i)=>!gt(num(lines[i].signed[0]),v)&&!gt(v,num(lines[i].signed[1]))),'Example outside its input bounds.')
       demand(eq(k[0]===0n?Z:mul(k,e),y),'Example at wrong target.')
       return {targetError:str(y),returned:str(add(num(target.reference),y)),
         sourceError:model==='plane'?str(e):null,coefficientOfQ:model==='plane'?str(div(e,q(-2n))):null,
         rowValues:values.map(str),within:!gt(abs(y),limit)}
    }
    const band=ends?chord(h,lines,out,l,u):null
    const example=ends?band.example:plainExample
    if(ends?!band.low:!l&&k[0]!==0n){
       out.passExample=example(Z)
       out.failExample=example(add(limit,q(1n)))
       return finish('unbounded')
    }
    const x=mul(l||Z,k),y=mul(u||Z,k)
    const a=ends?band.low:lo(x,y),b=ends?band.high:hi(x,y),worst=gt(abs(a),abs(b))?a:b
    const nearest=hi(a,lo(b,Z))
    out.interval=[str(a),str(b)]
    out.price=str(abs(worst))
    out.rangeWitnesses=[example(a),example(b)]
    if(!gt(abs(nearest),limit))out.passExample=example(nearest)
    if(gt(abs(worst),limit))out.failExample=example(worst)
    return finish(!out.passExample?'outside':out.failExample?'mixed':'within')
 }
 async function receipt(h,r,decision='open',note=''){
   demand(sealed.has(h)&&evaluated.has(r)&&r.request===h.id,'This result does not belong to this request. Recompute it.')
   demand(['open','accept','more','decline'].includes(decision)&&text(note,1600),'Invalid note or choice.')
   const body={format:'claim-window.tolerance-receipt/1',spec:h.spec,result:r,human:{decision,note}}
   return freeze({body,pin:await hash(asJson(body))})
 }
 async function verify(h,raw,pin){
   const data=parseFile(raw,pin)
   demand(sealed.has(h)&&data.result?.request===h.id&&asJson(data.spec)===asJson(h.spec),'A different tolerance request was used.')
   demand(await hash(raw)===pin,'The comparison fingerprint differs.')
   const checked=inspect(h,data.result.observed.map(row=>row.input))
   const rebuilt=await receipt(h,checked,data.human?.decision,data.human?.note)
   demand(asJson(rebuilt.body)===raw&&rebuilt.pin===pin,'The saved numerical result does not reproduce.')
   return {result:checked,human:rebuilt.body.human}
 }
 return {keep,reopen,inspect,receipt,verify,usesEnds,models:freeze(models),point,decimal:finiteDecimal,asJson,boundAtA:(t,k)=>finiteDecimal(str(div(parse(t,'limit',true),abs(parse(k,'rate',true)))))}
}
if(typeof module!=='undefined')module.exports={makeToleranceDesk}
