// Independent PAL Room 00 measurement. Reads only the two reference geometries.
// No imported program, claims of success, IDs or ring labels choose the outcome.
function inspectRoom(d){
 const tol=1e-9
 const malformed=()=>{throw new Error('This is not a complete numeric Room 00 trace. No pass was issued.')}
 const vector=v=>Array.isArray(v)&&v.length===3&&v.every(Number.isFinite)
 const state=s=>Array.isArray(s)&&s.length===2&&s.every((c,i)=>c&&c.id==='AB'[i]&&vector(c.p)&&vector(c.v))
 const max=(...v)=>Math.max(...v)
 const sub=(a,b)=>a.map((x,i)=>x-b[i])
 const add=(a,b)=>a.map((x,i)=>x+b[i])
 const scale=(k,a)=>a.map(x=>x*k)
 const err=(a,b)=>max(...sub(a,b).map(Math.abs))
 const dot=(a,b)=>a.reduce((v,x,i)=>v+x*b[i],0)
 const zero=[0,0,0],U=[4.5,0,0]
 const unsupported=()=>({scope:false,summary:'Outside this test. Select the reference or mirror geometry, unit masses, restitution 1 and zero gravity. No pass or failure inferred.'})
 if(!d||d.solver!=='pal.sphere.1'||!state(d.initial)||!Array.isArray(d.frames)||d.frames.length!==126||!d.frames.every(state))malformed()
 const units={p:'m',v:'m/s',m:'kg',r:'m',g:'m/s^2',impulse:'N s',time:'s'}
 if(Object.keys(units).some(k=>d.units?.[k]!==units[k])||d.e!==1||d.dt_s!==.008||
   !Array.isArray(d.m)||!Array.isArray(d.r)||d.m.length!==2||d.r.length!==2||
   !d.m.every(v=>v===1)||!d.r.every(v=>v===.75)||!vector(d.g)||err(d.g,zero)!==0)return unsupported()
 const s=d.initial[0].p[2]<0?1:-1
 const start=[-3.25,-1,-.5*s],at=[-1,-1,-.5*s],normal=[2/3,2/3,s/3]
 const pairErr=(c,x,u,y,v)=>max(err(c[0].p,x),err(c[0].v,u),err(c[1].p,y),err(c[1].v,v))
 if(pairErr(d.initial,start,U,zero,zero)!==0)return unsupported()
 const ev=d.event
 if(!ev||!state(ev.before)||!state(ev.after)||!Number.isFinite(ev.time)||
   ![ev.point,ev.normal,ev.impulse].every(vector)||typeof ev.applied!=='boolean')malformed()
 const a=ev.after[0].v,b=ev.after[1].v
 const fixedContact=ev.id===1&&Array.isArray(ev.bodies)&&ev.bodies.length===2&&ev.bodies[0]==='A'&&ev.bodies[1]==='B'
 const contact=max(Math.abs(ev.time-.5),err(ev.point,scale(.5,at)),err(ev.normal,normal),
  pairErr(ev.before,at,U,zero,zero),err(ev.after[0].p,at),err(ev.after[1].p,zero))
 const p=err(add(a,b),U)
 const energy=Math.abs((dot(a,a)+dot(b,b)-dot(U,U))/2)
 const speed=Math.abs(dot(sub(b,a),normal)-3)
 const sideways=Math.hypot(...sub(b,scale(dot(b,normal),normal)))
 const exchange=max(err(ev.impulse,b),err(ev.impulse,sub(U,a)))
 const target=max(err(b,[2,2,s]),err(a,[2.5,-2,-s]))
 let flight=0,first=-1
 for(const [i,f] of d.frames.entries()){
    const t=i/125
    const delta=i<=62?pairErr(f,add(start,scale(t,U)),U,zero,zero):
      pairErr(f,add(at,scale(t-.5,a)),a,scale(t-.5,b),b)
    if(delta>tol&&first<0)first=i
    flight=max(flight,delta)
 }
 if(![p,energy,speed,sideways,exchange,target,flight,contact].every(Number.isFinite))malformed()
 const conditions=[
   ['Contact geometry & time',fixedContact&&contact<=tol],
   ['Applied impulse & exchange',ev.applied&&exchange<=tol],
   ['Momentum',p<=tol],
   ['Kinetic energy',energy<=tol],
   ['Normal separation',speed<=tol],
   ['No sideways impulse',sideways<=tol],
   ['Both flights · 126 ticks',flight<=tol],
   ['Expected outgoing velocities',target<=tol]
 ]
 const pass=conditions.every(c=>c[1])
 const stated=d.check?.pass===true?'pass':d.check?.pass===false?'fail':'absent'
 const X=d.frames.at(-1)[1].p[0]
 const bridge=fixedContact&&contact<=tol&&flight<=tol&&p<=tol&&energy<=tol&&speed<=tol
 const lhs=sideways*sideways,rhs=9*(X-1)
 return {scope:true,pass,conditions,stated,s,sideways,first,flight,X,lhs,rhs,bridge,
   vz:b[2],id:typeof d.run==='string'&&validText(d.run,140)?d.run:'not supplied'}
}

let turnOfFile=0
function showRoom(data){
 const box=$('outcome')
 box.hidden=false
 box.replaceChildren()
 try{
   const r=inspectRoom(data)
   if(!r.scope){box.append(node('p','answer warn',r.summary));return}
   const f=n=>Math.abs(n)<1e-12?'0':String(+n.toPrecision(8))
   box.append(node('strong','',r.pass?'Matches the smooth reference within tolerance':'Fails the smooth reference'))
   box.append(node('p','note literal','Run ID as supplied · '+r.id+' · '+(r.s===1?'reference':'mirror')+' geometry. Saved verdict · '+r.stated+'.'))
   if(r.stated!=='absent'&&(r.stated==='pass')!==r.pass)box.append(node('p','answer warn','The supplied verdict disagrees with this check.'))
   for(const [name,status] of r.conditions){
     const line=node('div','line');line.append(node('span','',name),node('b',status?'pill':'pill rust',status?'Pass':'Fail'));box.append(line)
   }
   box.append(node('p','note topspace','Blue’s reported depth speed after contact is '+f(r.vz)+' m/s. Its sideways impulse is '+f(r.sideways)+' N·s.'))
   if(r.first>=0)box.append(node('p','answer warn','The first inconsistent flight sample is tick '+r.first+'.'))
   if(r.bridge)box.append(node('p','answer','Under the three checks, the sideways impulse squared should equal 9 × (X − 1), where X is Blue’s final horizontal position in metres. Here X = '+f(r.X)+'. Measured square '+f(r.lhs)+' vs. predicted '+f(r.rhs)+' in (N·s)².'))
   else box.append(node('p','answer warn','The shortcut using final x needs a consistent flight, contact and three passing mechanical checks. No conclusion from x alone here.'))
 }catch(err){box.append(node('p','answer warn',err.message))}
}
for(const [id,k] of [['tryReal','reference'],['trySwap','swap'],['tryOff','off']]){
 $(id).onclick=()=>{turnOfFile++;$('trace').value='';showRoom(roomExamples[k])}
}
$('trace').onchange=async()=>{
 const f=$('trace').files[0]
 if(!f)return
 const token=++turnOfFile
 $('trace').value=''
 $('outcome').hidden=false;set('outcome','Checking the selected local file…')
 try{
   if(f.size>262144)throw Error('Too large')
   const data=JSON.parse(await f.text())
   if(token===turnOfFile)showRoom(data)
 }catch{if(token===turnOfFile)set('outcome','Use a Room 00 JSON save up to 256 KiB. No result was accepted.')}
}
$('clearTrace').onclick=()=>{
 turnOfFile++;$('trace').value='';$('outcome').replaceChildren();$('outcome').hidden=true
}


;(()=>{
