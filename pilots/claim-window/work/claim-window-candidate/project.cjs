'use strict'
// Exact rational polynomial calculations. No eval, imports or executable input.
// Digits of a key (x,y,z) are exponents, each at most four before expansion.
function makePolynomialDesk(){
 const check=(ok,msg)=>{if(!ok)throw Error(msg)}
 function canon(n,d=1n){
   check(d!==0n,'A denominator must be positive.')
   if(d<0n){n=-n;d=-d}
   if(n===0n)return [0n,1n]
   let a=n<0n?-n:n,b=d
   while(b)[a,b]=[b,a%b]
   return [n/a,d/a]
 }
 const int=n=>[BigInt(n),1n],Z=int(0),U=int(1)
 const add=(a,b)=>canon(a[0]*b[1]+b[0]*a[1],a[1]*b[1])
 const neg=a=>[-a[0],a[1]],sub=(a,b)=>add(a,neg(b)),mul=(a,b)=>canon(a[0]*b[0],a[1]*b[1])
 const rat=(a,b)=>canon(BigInt(a),BigInt(b))
 const str=a=>a[1]===1n?String(a[0]):a[0]+'/'+String(a[1])
 const leanRat=a=>a[1]===1n?'('+a[0]+')':'('+a[0]+' / '+a[1]+')'
 const power=(a,e)=>canon(a[0]**BigInt(e),a[1]**BigInt(e))
 const ok=a=>a[0]===0n
 function append(m,k,v){
    const a=add(m.get(k)||Z,v)
    if(ok(a))m.delete(k)
    else {
      check(String(a[0]).length<=96&&String(a[1]).length<=96,'The expanded coefficients exceed the exact reader limit.')
      m.set(k,a)
    }
    return m
 }
 const atom=(c,k=0)=>append(new Map(),k,c)
 function plus(x,y,sgn=1){
   const m=new Map(x)
   for(const [i,v] of y)append(m,i,sgn===1?v:neg(v))
   return m
 }
 const minus=(x,y)=>plus(x,y,-1)
 function times(x,y){
    const m=new Map()
    for(const [i,a] of x)for(const [j,b] of y)append(m,i+j,mul(a,b))
    return m
 }
 function pow(x,e){let y=atom(U);for(let j=0;j<e;j++)y=times(y,x);return y}
 const exps=n=>[Math.floor(n/100),Math.floor(n/10)%10,n%10]
 const total=n=>exps(n).reduce((a,b)=>a+b,0)
 const degree=m=>Math.max(0,...Array.from(m.keys(),total))
 const X=atom(U,100),Y=atom(U,10),Zed=atom(U,1),reference=atom(rat(1,2),100)
 function parse(s){
   check(typeof s==='string'&&s.length<=360&&s.trim().length>0,'Enter one formula up to 360 characters.')
   check(/^[0-9xyz()\x20\t\n\r+*/^\-]+$/.test(s),'Use x, y, z, integers, +, −, *, /, ^ and parentheses. Use a fraction for a decimal.')
   const ts=s.match(/[0-9]+|[^\s]/g)||[]
   check(ts.length<=145,'Use at most 145 tokens.')
   let j=0
   const eat=x=>ts[j]===x?(++j,true):false
   const numeral=()=>{
     const t=ts[j++];check(typeof t==='string'&&/^(0|[1-9]\d{0,5})$/.test(t),'Use whole numbers through 999999 with no leading zeroes.')
     return Number(t)
   }
   const item=(p,lean,deg)=>({p,lean,deg})
   function base(){
     if(eat('(')){
       const t=sum()
       check(eat(')'),'Close each parenthesis.')
       return t
     }
     const i=['x','y','z'].indexOf(ts[j])
     if(i!==-1){j++;return item([X,Y,Zed][i],'(b '+i+')',1)}
     const v=numeral()
     return item(atom(int(v)),'('+v+' : ℝ)',0)
   }
   function factor(){
     if(eat('-')){const x=factor();return item(minus(new Map(),x.p),'(-'+x.lean+')',x.deg)}
     let a=base()
     if(eat('^')){
       const n=numeral()
       check(n<=4&&a.deg*n<=4,'The degree before cancellation must be at most four.')
       a=item(pow(a.p,n),'('+a.lean+' ^ '+n+')',a.deg*n)
     }
     return a
   }
   function product(){
     let a=factor()
     while(j<ts.length&&(ts[j]==='*'||ts[j]==='/')){
       if(eat('/')){
          const n=numeral();check(n>0,'Division requires a positive integer denominator.')
          a=item(times(a.p,atom(rat(1,n))),'('+a.lean+' / ('+n+' : ℝ))',a.deg)
       }else{
          j++;const b=factor()
          check(a.deg+b.deg<=4,'The degree before cancellation must be at most four.')
          a=item(times(a.p,b.p),'('+a.lean+' * '+b.lean+')',a.deg+b.deg)
       }
     }
     return a
   }
   function sum(){
     let a=product()
     while(j<ts.length&&(ts[j]==='+'||ts[j]==='-')){
       const sign=ts[j++],b=product()
       a=item(plus(a.p,b.p,sign==='+'?1:-1),'('+a.lean+' '+sign+' '+b.lean+')',Math.max(a.deg,b.deg))
     }
     return a
   }
   const f=sum()
   check(j===ts.length,'Use explicit multiplication and check parentheses, powers and denominators.')
   return f
 }
 const P=parse('2*x+2*y+z-9').p,Q=parse('2*(x^2+y^2+z^2)-x*(2*x+2*y+z)').p
 function reduce(poly,divisor,slot,n,k,den){
    let remainder=poly,quotient=new Map(),steps=0
    for(;;){
      let m=null
      for(const i of remainder.keys())if(exps(i)[slot]>=n&&(m===null||exps(i)[slot]>exps(m)[slot]))m=i
      if(m===null)return [quotient,remainder]
      check(++steps<120,'Reduction bound')
      const f=atom(mul(remainder.get(m),rat(1,den)),m-k)
      quotient=plus(quotient,f)
      remainder=minus(remainder,times(divisor,f))
    }
 }
 // P is monic in z. On its plane, Q reduces to an x-quadratic with leading coefficient 10.
 const dropZ=poly=>reduce(poly,P,2,1,1,1)
 const [lift,Qplane]=dropZ(Q)
 function decompose(err){
   const [p,r]=dropZ(err)
   const [q,rest]=reduce(r,Qplane,0,2,200,10)
   const a=minus(p,times(q,lift))
   check(!minus(err,plus(plus(times(a,P),times(q,Q)),rest)).size,'Coefficient identity failed')
   return {p,r,a,q,rest}
 }
 function ordered(m){return Array.from(m.entries()).sort((a,b)=>total(b[0])-total(a[0])||b[0]-a[0])}
 function polynomial(m,lean=false){
    const terms=ordered(m).map(([key,r],n)=>{
        const xs=exps(key).map((e,i)=>e===0?'':(lean?'(b '+i+')':'xyz'[i])+(e>1?'^'+e:'')).filter(Boolean)
        if(lean)return [leanRat(r),...xs].join(' * ')
        const positive=r[0]>0n, abs=positive?r:neg(r)
        if(!xs.length||abs[0]!==abs[1])xs.unshift(str(abs))
        return (positive?(n?' + ':''):(n?' − ':'−'))+xs.join('·')
    })
    return terms.join(lean?' + ':'')||'0'
 }
 function at(poly,point){
   let out=Z
   for(const [key,c] of poly){
     const t=exps(key)
     let v=c
     for(let i=0;i<3;i++)v=mul(v,power(point[i],t[i]))
     out=add(out,v)
   }
   return out
 }
 const dot=(x,y,z)=>[int(x),int(y),int(z)]
 const common=[dot(2,2,1),[rat(9,2),Z,Z],[rat(17,4),rat(-1,4),U],dot(4,1,-1),[rat(5,2),U,int(2)]]
 const affine=[common[0],common[2],[rat(13,4),rat(1,4),int(2)]]
 const addOn=[dot(4,0,1),dot(0,0,0),dot(1,0,0),dot(0,1,0),dot(0,0,1)]
 function point(d,p){return d==='space'||(ok(at(P,p))&&(d==='plane'||ok(at(Q,p))))}
 function find(d,e){
   const witness=b=>point(d,b)&&!ok(at(e,b))
   for(const b of [...common,...addOn,dot(3,1,1),...affine])if(witness(b))return b
   if(d==='circle'){
     for(let k=-5;k<=5;k++){
        const step=rat(9,10+16*k+10*k*k)
        const b=[add(int(2),step),add(int(2),mul(step,int(k))),sub(U,mul(step,int(2+2*k)))]
        if(witness(b))return b
     }
   }else{
     for(let x=0;x<=4;x++)for(let y=0;y<=4;y++)for(let k=0;k<=(d==='space'?4:0);k++){
       const b=dot(x,y,d==='space'?k:9-2*x-2*y)
       if(witness(b))return b
     }
   }
   return null
 }
 const status=(p,d,parts)=>!p.size||(d==='circle'?!parts.rest.size:d==='plane'?!parts.r.size:false)
 function compute(input,d){
    check(['circle','plane','space'].includes(d),'Freeze your domain first.')
    const expr=parse(input),err=minus(expr.p,reference),form=degree(err),parts=decompose(err)
    const vector=b=>({xyz:b.map(str),expected:str(at(reference,b)),got:str(at(expr.p,b)),difference:str(at(err,b))})
    const coverage={}
    for(const name of ['circle','plane','space']){
      const yes=status(err,name,parts)
      const b=yes?null:find(name,err)
      coverage[name]={status:yes?'equal':b?'different':'open',witness:b?vector(b):null}
    }
    const probes=form<=1?[...affine,addOn[1]]:[...common,...addOn]
    const used=form<=1?(d==='space'?4:3):d==='circle'?5:d==='plane'?6:10
    // For higher degrees these comparisons are illustrations only.
    const sample=probes.map(vector).slice(0,used)
    if(form<=2)check(sample.every(r=>r.difference==='0')===(coverage[d].status==='equal'),'Probe and identity results disagree.')
    const details={input,domain:d,expression:expr.lean,normalized:polynomial(expr.p),error:polynomial(err),degree:form,
       shape:form<=1?'affine':form<=2?'quadratic':'higher',
       planeFactor:polynomial(parts.a),circleFactor:polynomial(parts.q),remainder:polynomial(parts.rest),coverage,sample}
    return {expr,err,parts,details}
 }
 function generate(raw,d,ns='Generated'){
   check(/^(Generated|Example[0-9]+)$/.test(ns),'Only registered module names.')
   const {expr,err,parts,details:t}=compute(raw,d),status=t.coverage[d]
   check(status.status!=='open','No decisive certificate yet.')
   const asLean=m=>polynomial(m,true)
   const literal=s=>{check(/^-?\d+(\/\d+)?$/.test(s),'Expected fraction');return '('+s.replace('/',' / ')+')'}
   const coeff=(m,k)=>leanRat(m.get(k)||Z)
   const args=(m,ks)=>ks.map(k=>coeff(m,k)).join(', ')
   const scope='.'+d
   const flags={circle:'Circle',plane:'Plane',space:'Space'}
   const set=flags[d]
   const xs=['import Formula','','noncomputable section','namespace WindowBridge.'+ns,
      'open CollisionRing Domains Formula RoomA.Budget','set_option maxHeartbeats 3600000','',
      'def returned ('+(expr.lean.includes('(b ')?'b':'_b')+' : V) : ℝ := '+expr.lean,'',
      'theorem expansion (b : V) : error returned b = '+asLean(err)+' := by',
      '  unfold error returned lastX','  ring','']
   const emit=(...a)=>xs.push(...a)
   const shape=t.shape
   if(shape==='affine')emit('theorem shape : RoomB.affine returned := by',
     '  refine ⟨'+args(expr.p,[100,10,1,0])+', ?_⟩','  intro b','  unfold returned','  ring','')
   if(shape==='quadratic')emit('theorem shape : QuadraticOn '+set+' (error returned) := by',
     '  refine ⟨'+args(err,[200,20,2,110,101,11,100,10,1,0])+', ?_⟩',
     '  intro b _','  rw [expansion]','  ring','')
   if(status.status==='different'){
     const pt=status.witness.xyz.map(literal).join(',')
     emit('def probe : V := !₂['+pt+']','theorem inside : probe ∈ inputs '+scope+' := by')
     if(d==='space')emit('  exact Set.mem_univ _')
     else emit('  apply Formula.'+d+'_input.mpr','  norm_num [Formula.P, Formula.Q, probe]')
     const w=status.witness
     emit('','theorem values : lastX probe = '+literal(w.expected)+' ∧ returned probe = '+literal(w.got)+' := by',
       '  norm_num [probe, lastX, returned]','',
       'theorem verdict : ¬ Keeps returned '+scope+' := by',
       '  apply Formula.witness probe inside','  rw [values.1, values.2]','  norm_num','')
   }else{
     emit('theorem verdict : Keeps returned '+scope+' := by')
     if(shape==='affine')emit('  apply (affine_'+d+' shape).mpr','  norm_num [RoomB.three, RoomB.third, returned, lastX, blueOut, other]')
     else if(shape==='quadratic')emit('  apply (quad_'+d+' shape).mpr',
       '  norm_num [FiveOn, FiveExtra, RoomA.testPoint, error, returned, lastX, blueOut, incoming, other]')
     else{
       if(d==='circle')emit('  apply Formula.circle_certificate returned (fun b => '+asLean(parts.a)+') (fun b => '+asLean(parts.q)+')')
       if(d==='plane')emit('  apply Formula.plane_certificate returned (fun b => '+asLean(parts.p)+')')
       if(d==='space')emit('  apply Formula.space_certificate returned')
       emit('  intro b',d==='circle'?'  unfold returned lastX Formula.P Formula.Q':'  unfold returned lastX Formula.P','  ring')
     }
     emit('')
   }
   emit('end WindowBridge.'+ns,'')
   return xs.join('\n')
 }
 const p='(2*x + 2*y + z - 9)',q='(2*(x^2+y^2+z^2) - x*(2*x+2*y+z))'
 const presets={
   base:['Original','x/2'],zero:['Add zero','x/2 + 0'],plane:['Plane edit','x/2 + '+p],circle:['Circle edit','x/2 + '+q],
   tilt:['Passes both probes','x/2 + '+p+'*(x-y)'],cubic:['Passes all ten','x/2 + (1-y-z)*'+q],
   miss:['Shift the position','x/2 + 1'],another:['A different rewrite','(3*x - x)/4'],
   beyond:['Fourth degree','x/2 + '+p+'^2*'+q]
 }
function project(raw){
   const expr=parse(raw),err=minus(expr.p,reference),parts=decompose(err)
   const asQ=t=>{const [a,b='1']=t.split('/');return rat(a,b)}
   function value(xyz){
     const pt=xyz.map(asQ)
     return {xyz,expected:str(at(reference,pt)),got:str(at(expr.p,pt)),error:str(at(err,pt))}
   }
   const pairs=m=>ordered(m).map(([i,c])=>[...exps(i).slice(0,2),str(c)])
   return {value,plane:pairs(parts.r),circle:pairs(parts.rest),error:polynomial(err),
      planeDegree:degree(parts.r),degree:degree(err),planeError:polynomial(parts.r),
      circleError:polynomial(parts.rest),expression:expr.lean,
      circleWitness:parts.rest.size?find('circle',err)?.map(str):null}
 }
 return {inspect:(s,d)=>compute(s,d).details,generate,presets,project}
}
if(typeof module!=='undefined')module.exports={makePolynomialDesk}
