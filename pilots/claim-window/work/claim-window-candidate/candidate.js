'use strict'
// The exact position calculation, compatibility with a measurement and
// membership in a formula class answer three different questions.
function candidateDesk(T,P,chart,api){
 const {demand,asJson,sha}=api
 function q(n,d=1n){
   demand(d!==0n,'A fraction requires a denominator.')
   if(!n)return [0n,1n]
   if(d<0n){n=-n;d=-d}
   let a=n<0n?-n:n,b=d
   while(b)[a,b]=[b,a%b]
   const v=[n/a,d/a]
   demand(v.every(u=>String(u).length<=4096),'Coefficient budget reached. No conclusion.')
   return v
 }
 const Q=s=>{const [a,b='1']=String(s).split('/');return q(BigInt(a),BigInt(b))}
 const str=v=>v[1]===1n?String(v[0]):v[0]+'/'+String(v[1])
 const z=Q(0),unit=Q(1),neg=a=>[-a[0],a[1]]
 const mul=(a,b)=>q(a[0]*b[0],a[1]*b[1]),div=(a,b)=>q(a[0]*b[1],a[1]*b[0])
 const add=(a,b)=>q(a[0]*b[1]+a[1]*b[0],a[1]*b[1]),sub=(a,b)=>add(a,neg(b))
 const le=(a,b)=>a[0]*b[1]<=a[1]*b[0],abs=a=>a[0]<0n?neg(a):a
 const pow=(a,n)=>q(a[0]**BigInt(n),a[1]**BigInt(n))
 // Arrays are rational coefficients of a^d, a^(d-1)b, ..., b^d.
 function sum(x,y){
    return Array.from({length:Math.max(x.length,y.length)},(_,i)=>add(x[i]||z,y[i]||z))
 }
 const scale=(p,r)=>p.map(v=>mul(r,v))
 function times(p,r){
   if(!p.length||!r.length)return []
   const x=Array(p.length+r.length-1).fill(z)
   p.forEach((a,i)=>r.forEach((b,j)=>x[i+j]=add(x[i+j],mul(a,b))))
   return x
 }
 function exp(p,n){let a=[unit];for(let j=0;j<n;j++)a=times(a,p);return a}
 function change(p,l,r){
    const n=p.length-1
    return p.reduce((a,c,i)=>sum(a,scale(times(exp(l,n-i),exp(r,i)),c)),[])
 }
 function trim(p){let n=p.length;while(n&&p[n-1][0]===0n)n--;return p.slice(0,n)}
 // Exact division below is on the a=1 chart only. The final identity
 // restores the full homogeneous degree, including a=0.
 function divide(p,b){
   demand(b.length>0,'Cannot divide by the zero polynomial.')
   let a=trim(p),d=[]
   while(a.length>=b.length){
      const i=a.length-b.length,k=div(a.at(-1),b.at(-1)),t=[...Array(i).fill(z),k]
      a=trim(sum(a,scale(times(b,t),Q(-1))));d=sum(d,t)
   }
   return [d,a]
 }
 const quot=(a,b)=>{const [v,r]=divide(a,b);demand(!r.length,'Exact division failed.');return v}
 function gcd(a,b){
   while(b.length)[a,b]=[b,divide(a,b)[1]]
   return a.length?scale(a,div(unit,a.at(-1))):[]
 }
 const repeated=p=>gcd(p,p.slice(1).map((a,i)=>mul(a,Q(i+1))))
 function squares(p){
    let r=trim(p),g=[unit]
    const n=p.length-r.length
    if(!r.length)return {n:0,g:[unit],r:p}
    while(r.length>2){
      const u=repeated(r)
      if(u.length<=1)break
      const t=quot(u,repeated(u))
      demand(t.length>1,'Expected a proper square.')
      g=times(g,t);r=quot(r,times(t,t))
    }
    const reconstructed=times(times(g,g),r).concat(Array(n).fill(z))
    demand(asJson(reconstructed.map(str))===asJson(p.map(str)),'Lost degree during factorization.')
    return {n,g,r}
 }
 function actual(a,b){
    const d=add(mul(Q(10),add(mul(a,a),mul(b,b))),mul(Q(16),mul(a,b)))
    const x=add(Q(2),div(mul(Q(9),mul(a,a)),d)),y=add(Q(2),div(mul(Q(9),mul(a,b)),d))
    const h=sub(Q(9),mul(Q(2),add(x,y)))
    return [x,y,h].map(str)
 }
 function checkCone(p,s,project,eta){
   const {n,g,r}=squares(p)
   const ans={original:p.map(str),powerOfA:n,square:g.map(str),reduced:r.map(str),tree:''}
   let witness,steps=0
   // Before splitting a cone, evaluate the original formula at the proposed
   // violation. A root of the square factor is not a failure.
   function walk(v,a,b,c,d,depth){
     if(++steps>511)return '?'
     if(v.every(x=>x[0]>=0n))return 'L'
     for(const [j,k] of [[a,b],[c,d],[a+c,b+d]]){
       const w=project.value(actual(q(j),q(k*BigInt(s))))
       if(!le(abs(Q(w.error)),eta)){witness=w;return 'X'}
     }
     if(depth>=40)return '?'
     const l=walk(change(v,[Q(2),unit],[z,unit]),2n*a,2n*b,a+c,b+d,depth+1)
     if(witness)return 'X'
     const h=walk(change(v,[unit,z],[unit,Q(2)]),a+c,b+d,2n*c,2n*d,depth+1)
     return 'I'+l+h
   }
   ans.tree=walk(r,1n,0n,0n,1n,0)
   return witness?{witness}:ans
 }
 function ring(project,eta){
   const etaQ=Q(eta)
   const short=project.circleWitness
   if(short){
      const w=project.value(short)
      if(!le(abs(Q(w.error)),etaQ))return {status:'fails',witness:w}
   }
   if(!project.circle.length)return {status:'holds',reason:'zero circle remainder'}
   if(project.planeDegree>2)return {status:'open',reason:'circle inequality here requires a plane quadratic'}
   // For each sign of b, multiply eta ± u by den^2. No sample ever
   // establishes a positive answer. A leaf is a coefficient certificate.
   const records=[]
   for(const sign of [1,-1]){
      const D=[Q(10),Q(16*sign),Q(10)]
      const X=sum(scale(D,Q(2)),[Q(9)]),Y=sum(scale(D,Q(2)),[z,Q(9*sign)])
      let U=Array(5).fill(z)
      for(const [i,j,c] of project.plane){
         const v=times(times(exp(X,i),exp(Y,j)),exp(D,2-i-j))
         U=sum(U,scale(v,Q(c)))
      }
      for(const side of [1,-1]){
         const C=sum(scale(times(D,D),etaQ),scale(U,Q(side)))
         const proof=checkCone(C,sign,project,etaQ)
         if(proof.witness)return {status:'fails',witness:proof.witness}
         records.push({sign,side,...proof})
      }
   }
   const proved=records.every(q=>!q.tree.includes('?'))
   return {status:proved?'holds':'open',reason:proved?'four nonnegative forms':'subdivision budget reached',records}
 }
 async function audit(h,r,formula){
   // Re-use the frozen 1.5 question and the *calculation*. An annotation is
   // never part of this mathematical inference and cannot move between users.
   const basis=await T.receipt(h,r)
   const p=P.project(formula),v=h.spec,model=v.model
   const target=p.value(v.target.xyz)
   const atTarget=le(abs(Q(target.error)),Q(v.limit))
   const rows=r.observed.map(o=>{
     const w=p.value(o.position),e=Q(w.error)
     return {index:o.index,...w,allowed:o.signed,inside:le(Q(o.signed[0]),e)&&le(e,Q(o.signed[1]))}
   })
   const fitsRows=rows.every(o=>o.inside)
   const probes=[['2','2','1'],['9/2','0','0'],['17/4','-1/4','1'],['4','1','-1'],['5/2','1','2']].map(p.value)
   const degree=model==='direct'?'unused':p.planeDegree<=2?'holds':'fails'
   let region={status:'unused'}
   if(model==='plane'||model==='band')region=ring(p,model==='plane'?'0':v.allowance)
   if(model==='line'){
     const values=[['2','2','1'],['17/4','-1/4','1']].map(p.value)
     const witness=values.find(vv=>!le(abs(Q(vv.error)),Q(v.allowance)))
     region=witness?{status:'fails',witness,values}:{status:'holds',values}
   }
   const admissible=!fitsRows||degree==='fails'||region.status==='fails'?'fails':
     region.status==='open'?'open':'holds'
   if(admissible==='holds'){
      demand(!r.conflict,'An accepted formula conflicts with the reading constraints.')
      if(r.interval)demand(le(Q(r.interval[0]),Q(target.error))&&le(Q(target.error),Q(r.interval[1])),'A compatible value lies outside the interval.')
   }
   const summary={format:'claim-window.candidate/1',request:h.id,calculation:basis.pin,
      rule:chart.replay.raw,formula,formulaPin:await sha(new TextEncoder().encode(formula)),
      expression:p.expression,error:p.error,planeError:p.planeError,circleRemainder:p.circleError,
      degree:p.degree,planeDegree:p.planeDegree,degreeCondition:degree,
      target,atTarget,rows,probes,rangeStatus:r.status,fitsRows,region,admissible}
   const raw=asJson(summary)
   demand(raw.length<=200000,'Detailed calculation too large to save. No certificate issued.')
   return {data:summary,raw,pin:await sha(new TextEncoder().encode(raw))}
 }
 async function reopen(h,r,raw,key){
    demand(typeof raw==='string'&&raw.length<=200000&&typeof key==='string'&&/^[0-9a-f]{64}$/.test(key),'Provide the candidate file and its fingerprint.')
    demand(await sha(new TextEncoder().encode(raw))===key,'Candidate fingerprint mismatch.')
    const d=JSON.parse(raw)
    demand(d?.request===h?.id,'This candidate belongs to another request.')
    const c=await audit(h,r,d.formula)
    demand(c.raw===raw&&c.pin===key,'These readings or the saved checks differ. Recompute on the intended comparison.')
    return c
 }
 const samples={
   original:'x/2',
   hidden:'x/2 + (1-z)/2',
   maximum:'x/2 + (27-8*x-2*z)*(7+2*z)/8100 + 4*(9*x/2-x^2-y^2-z^2)/225',
   source:'x/2 + (9*x/2-x^2-y^2-z^2)/100',
   wrong:'x/2 + (9*x/2-x^2-y^2-z^2)/50',
   onplane:'x/2 + (2*x+2*y+z-9)*x^3',
   hiddenDegree:'x/2 + (9*x/2-x^2-y^2-z^2)*(z-1)',
   hiddenGap:'x/2 + (2*z-1)^2/900',
   justEnough:'x/2 + (2*z-1)^2/1000'
 }
 return {audit,reopen,samples}
}
if(typeof module!=='undefined')module.exports={candidateDesk}
