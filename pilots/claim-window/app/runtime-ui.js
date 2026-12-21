const live=makeRunDesk(RUNTIME,{demand,sha,asJson},desk,readStraight)
const rv=k=>get('run'+k),rs=(k,v)=>say('run'+k,v),vis=(k,b)=>show('run'+k,b)
let measured=null,program=null,attached=null,currentFile='',revision=0,focused=0
const machineNames={pal:'PAL Room 00',half:'Half the velocity',sign:'The hidden switch',circle:'Circle edit',user:'Your function'}
function unconfirm(){
 revision++;rs('Confirm','');vis('Confirm',false)
}
function forgetRun(drop=false){
 dvReset()
 unconfirm();measured=null;vis('Report',false);vis('Error',false);rs('Error','')
 if(drop){
    program=null;attached=null;currentFile=''
    for(const k of ['Trace','Saved','Stamp','StampFile','File'])rv(k).value=''
    rv('Reopen').open=false
    each('[data-vm]',b=>selected(b,false))
    rv('Again').disabled=true
    rs('State','Select a card to execute the bytes here.')
 }
}
function showProgram(){
 mode('program')
 rs('Scope',label(frozen.spec.domain)+'  /  '+small(frozen.id))
 say('dmTitle','Does the program keep the promise?')
 say('dmLead','Run the actual bytes. Check the returned position against x / 2 and see which inputs your frozen request covers.')
 window.scrollTo(0,0)
}
listen('runStart',showProgram)
listen('runBack',()=>{mode('dCurrent');window.scrollTo(0,0)})
const substep='1/'+String(1n<<1075n)
function shortExact(n){
 if(n===substep)return '2⁻¹⁰⁷⁵'
 if(n==='-'+substep)return '−2⁻¹⁰⁷⁵'
 if(n==='-1/4503599627370496')return '−2⁻⁵²'
 return n
}
const fmt=v=>v==='-0'?'−0':v==='5e-324'?'2⁻¹⁰⁷⁴':v==='-1e-323'?'−2⁻¹⁰⁷³':v
const coordsRun=row=>'('+row.xyz.map(fmt).join(', ')+')'
function caseName(row){
 if(row.label.startsWith('turn:'))return row.label.slice(5)+'° turn'
 if(row.label.startsWith('case '))return 'Input '+row.ticket+'  ·  '+coordsRun(row)
 return ({smooth:'Smooth impact',swap:'Velocity swap',off:'No impulse','half step':'Smallest positive x','plane point':'Plane probe','zero vector':'Zero vector'})[row.label]||row.label
}
function plotProgram(data,current){
 const group=rv('Dots');group.replaceChildren();vis('Spot',false)
 const svg=(tag,attrs,s='')=>{
   const el=document.createElementNS('http://www.w3.org/2000/svg',tag)
   for(const [k,v] of Object.entries(attrs))el.setAttribute(k,v)
   el.textContent=s;group.append(el);return el
 }
 const limits=(x,z)=>[166-(27-8*x-2*z)*119/(3*Math.sqrt(10)),159-(2*z-1)*119/Math.sqrt(10)]
 const room=data.identity.kind==='room'
 for(const [j,row] of RUNTIME.programs.rows.slice(0,8).entries()){
   const [x,y]=limits(row[0]/4,row[2]/4)
   const seeds=data.rows.filter(v=>v.ticket&&v.xyz.every((t,i)=>Number(t)===row[i]/4))
   const failed=seeds.some(m=>!m.equal),picked=seeds.includes(current)
   const color=failed?'#b84e1a':seeds.length?'#167262':'#c9cfc4'
   if(picked)svg('circle',{cx:x,cy:y,r:15,fill:'none',stroke:'#203f38','stroke-width':1.8})
   const dot=svg('circle',{cx:x,cy:y,r:10,fill:color,stroke:'white','stroke-width':2,role:'button',tabindex:0,'data-spot':j+1,
       'aria-label':'Velocity '+(j+1)+', '+row.slice(0,3).map(k=>k/4).join(', ')+(seeds.length?' · inspect cases':' · no exact observation')})
   const inspect=focus=>{
      if(!seeds.length){
         rs('Spot','Point '+(j+1)+' at ('+row.slice(0,3).map(k=>k/4).join(', ')+') was never reached exactly in these runs.');vis('Spot',true);return
      }
      const next=seeds[(seeds.indexOf(current)+1)%seeds.length]
      pickProgram(data.rows.indexOf(next))
      if(focus)group.querySelector('[data-spot="'+(j+1)+'"]').focus({preventScroll:true})
   }
   dot.onclick=()=>inspect(false)
   dot.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();inspect(true)}}
   svg('text',{x:166+(x-166)*1.205,y:159+(y-159)*1.205+4,'text-anchor':'middle'},String(j+1))
 }
 if(!current.circle){
    const [x,y]=limits(+current.xyz[0],+current.xyz[2])
    if(room&&current.label.startsWith('turn:'))svg('circle',{cx:x,cy:y,r:10,fill:'#fff7e6',stroke:'#bb4b13','stroke-width':3})
 }
 rs('Centre',current.circle?'On circle':current.plane?'In plane':'Off plane')
 rs('Under',current.circle?'exact input':'exact bit check')
 rs('Legend',room?'Select any point. Green was reached exactly. Grey was missed. A hollow orange mark shows a rounded turn.':'Select point 7 or 8 again to cycle through its signed zeros. Orange means at least one input failed.')
}
function pickProgram(index){
 if(!measured)return
 const data=measured.body,rows=data.rows
 focused=(index+rows.length)%rows.length
 const row=rows[focused],room=data.identity.kind==='room'
 rv('Select').value=String(focused)
 if(room){
   if(focused>=5)rv('Angle').value=String(focused-5)
   rs('Degree',focused>=5?'Turn '+(focused-5)+'° · Drag to inspect':'Drag to select a whole-degree turn')
 }
 for(const b of rv('Shortcuts').querySelectorAll('button'))selected(b,+b.dataset.index===focused)
 rs('Input','Velocity '+coordsRun(row))
 rv('In').classList.toggle('warn',!row.inScope)
 rs('In',row.inScope?'In your request':'Outside your request')
 rs('Actual',fmt(row.value))
 rs('Expected',row.expected===substep?shortExact(row.expected):String(Number(row.xyz[0])/2))
 rv('Note').classList.toggle('warn',!row.equal||!row.inScope)
 let note=row.equal?'The returned position equals x / 2 exactly.':'The program differs from x / 2 by '+shortExact(row.difference)+' m.'
 if(!row.inScope)note+=' This input is outside the frozen '+data.domain+'. It cannot decide your request.'
 else if(!row.equal)note+=' This one input disproves exact agreement.'
 rs('Note',note)
 let clue=''
 if(room){
   if(data.snapshot?.scene==='mirror')clue='This is the mirrored run. We retain the signed velocity exactly and compare it with the original domain. No reflection is silently applied.'
   else if(row.label==='swap')clue='Blue took all of Copper’s incoming velocity. The flight formula still holds even though this exchange fails smooth contact.'
   else if(row.label==='off')clue='The collision response was disabled. Blue stayed still. A correct flight calculation alone cannot check impact physics.'
   else if(row.label==='smooth')clue='The smooth reference leaves Blue with velocity (2, 2, 1). Free flight lasts exactly half a second.'
   else if(row.label==='turn:17')clue='Both circle equations round to equality. The exact plane residual is −2⁻⁵². This velocity is already outside the mathematical plane.'
   else if(row.label==='turn:328')clue='The reference native build returned 1.0949699399022337 m and the room returned 1.094969939902234 m. Each halved its own measured velocity.'
   else if(row.floatCircle&&!row.circle)clue='Rounded arithmetic reports equality. The full binary fractions do not satisfy both circle equations.'
   else clue=row.circle?'This measured velocity corresponds to signed input '+row.ticket+'.':'Exact circle membership requires both residuals to be zero.'
 }else if(row.label==='half step')clue='This velocity lies on the plane. Its exact answer is halfway between 0 and the smallest positive binary64 value. No single value of that format can return it.'
 else if(row.ticket>=7&&row.ticket!==null)clue='A signed zero can change a program branch while leaving the real velocity unchanged. Compare input 8 with input 12.'
 else if(row.diagnostic)clue='This extra probe tests a change in domain. It is separate from the twelve circle inputs.'
 else clue='The exact comparison uses the returned bits. A signed-zero variant may share this velocity.'
 rs('Caveat',clue)
 rs('Numbers',['Selected case   '+caseName(row),'Position   '+row.value+' m (round-trip decimal)','Expected   '+row.expected+' m (exact)','Difference   '+row.difference+' m (exact)','Plane residual   '+row.planeGap,'Energy equation residual   '+row.circleGap,'','Input words (hexadecimal)',...row.input,'Output word   '+row.output,...(row.responses?['','Trace, after contact and tick 125 response fingerprints',...row.responses]:[])].join('\n'))
 plotProgram(data,row)
}
async function matchReplay(body){
 const ref=RUNTIME.examples[body.identity.key]
 if(body.snapshot)return 'This single save was checked on a fresh instance. It is separate from the recorded 365-run Lean example.'
 if(!ref||ref.binary!==body.identity.binary)return 'No recorded Lean example is attached to this program. The general coverage rule and the fresh execution are separate evidence.'
 const rows=body.rows.slice(0,ref.count)
 const digest=await sha(new TextEncoder().encode(rows.map(r=>[r.label,...r.input,r.output].join('|')+'\n').join('')))
 demand(digest===ref.sha&&rows.length===ref.count,'This program produced different words from the recorded example. Inspect the runtime before relying on this replay.')
 return 'The module bytes and all '+ref.count+' sets of input and output words match the recorded Lean example. '+(body.identity.kind==='room'?'Lean checks the measured horizontal values. It does not predict other histories.':'The proof concerns the twelve circle inputs. Extra probes test where the promise ends.')
}
function renderProgram(run){
 const d=run.body,t=d.totals,room=d.identity.kind==='room'
 const single=!!d.snapshot
 const bad=d.rows.findIndex(o=>o.inScope&&!o.equal)
 const title=machineNames[d.identity.key]
 rs('Source',title+'  /  '+small(d.identity.binary))
 rs('Badge',bad>=0?'Exact counterexample':room?'Live observations':d.status==='covered'?'All twelve inputs covered':'Partial check')
 rv('Top').dataset.result=d.status
 rs('Verdict',single?'All 126 frames reproduced':room&&bad<0?'Blue’s flight, measured in the running room':bad>=0?'One required input is enough to say no':'Every binary circle input agrees')
 if(room){
   const all=d.rows.filter(m=>m.equal).length
   rs('Why',all+' of '+d.rows.length+' runs returned exactly x / 2. Of these runs, '+t.considered+' supplied inputs in the '+(d.domain==='space'?'whole space':d.domain)+'. These observations establish what happened on the tested runs.')
 }else{
   rs('Why',bad>=0?'The program missed '+t.fail+' of '+t.considered+' required cases tried. Inspect the first miss below.':
    'For this three-input function, twelve signed inputs exhaust the exact binary64 points on this specific circle. A different domain needs its own check.')
 }
 if(single)rs('Why','Your '+d.snapshot.scene+' save matches the fresh execution, including the event and complete trajectory. The position check below uses the words from the fresh run. Matching a save cannot authenticate its history or preserve a zero sign lost in JSON.')
 const meters=rv('Meters');meters.replaceChildren()
 const figures=single?[[126,'Frames reproduced'],['500 ms','Moment of contact'],[d.rows[0].equal?'Exact':'Different','Position vs x / 2']]:room?[[t.agree+' / '+t.considered,'Matches inside your request'],[t.geometric+' / 8','Exact circle velocities reached'],[t.runs,'Runs · three queries each']]:
     [[d.rows.slice(0,8).filter(v=>v.equal).length+' / 8','Ordinary inputs'],[d.rows.slice(0,12).filter(v=>v.equal).length+' / 12','Including signed zeros'],[t.agree+' / '+t.considered,'All tested in your request']]
 for(const [n,h] of figures){const a=mk('div');a.append(mk('b',n),mk('span',h));meters.append(a)}
 const menu=rv('Select');menu.replaceChildren()
 d.rows.forEach((o,i)=>menu.add(new Option(caseName(o)+(o.inScope&&!o.equal?' · miss':''),String(i))))
 const buttons=rv('Shortcuts');buttons.replaceChildren()
 const options=room?['smooth','swap','turn:17','turn:328']:['case 8','case 12','plane point','half step']
 const keys=room?['Smooth','Swap','17°','328°']:['Input 8','Input 12','Plane','Half step']
 for(const k of ['Prev','Next','Select'])rv(k).disabled=single
 if(!single)options.forEach((v,i)=>{
    const b=mk('button',keys[i]);b.dataset.index=String(d.rows.findIndex(o=>o.label===v));b.onclick=()=>pickProgram(+b.dataset.index)
    buttons.append(b)
 })
 vis('Sweep',room&&!single)
 if(room&&!single){
    const a=t.angleSweep
    const stripe=rv('Stripe');stripe.replaceChildren()
    for(const o of d.rows.slice(5)){
      const tick=mk('span')
      tick.style.background=o.circle?'#143c32':o.floatCircle?'#dd8e51':'#daddce'
      stripe.append(tick)
    }
    rs('Angular',a.total+' whole-degree turns. Ordinary floating-point arithmetic reports '+a.floatCircle+' exact matches. Only '+a.exactCircle+' satisfy both equations in the exact fractions. Dark green marks exact hits. Orange marks rounded-only hits. Grey marks the remaining turns.')
    const native=RUNTIME.native
    rs('Native','Separate recorded check. The native Rust build and this room agreed on all four measured words in '+native.agreed+' of '+native.fullCalls+' runs. See 328° for a difference in the position itself. Both builds kept x / 2 in every measured run.')
 }
 rs('Limit',room?'The program is the Rust module extracted from PAL Room 00. Each case checks a full trace against separate contact and final queries. This tests the reported positions and velocities. The words are read from the module’s numerical responses. The collision law, display, compiler and earlier history remain separate questions.':
   'This check concerns the single exported function and the selected domain. The arithmetic interface excludes external state. A match on binary circle inputs does not prove an identity over all real numbers or discharge the other PAL requirements.')
 rs('Program',asJson({request:d.request,formula:d.expression,selected:d.identity.selected,module:d.identity.binary,bytes:d.identity.bytes,protocol:d.experiment,run:run.pin,snapshot:d.snapshot})+'\n'+(d.instructions?d.instructions.join('\n'):'No host imports. The reader issued trace, inspect B after contact, and inspect B at tick 125 for each case.'))
 rs('ProofIntro','The recorded Lean proofs establish the list, the transfer rule and the numerical relationships in the recorded examples. They assume the link from measured words to a running implementation. This page reruns the program and checks the bits. It does not rerun Lean.')
 rs('Lean',RUNTIME.source+'\n\n'+asJson(RUNTIME.proof.replay)+'\n\n'+RUNTIME.sample+'\n\n'+asJson(RUNTIME.observed.replay))
 measured=run
 pickProgram(single?0:bad>=0?bad:room?d.rows.findIndex(o=>o.label==='turn:17'):0)
 vis('Report',true);rv('Top').scrollIntoView({block:'start'})
}
function stopped(msg){
 vis('Report',false);rs('Error',msg);vis('Error',true)
 rs('State','No accepted run.')
 rv('Error').scrollIntoView({block:'nearest'})
}
async function runProgram(key,verify=false){
 if(!frozen||editing||working||currentMode!=='program')return
 working=true
 const start=frozen
 forgetRun()
 const count=revision
 let chosen=program,clip=key?null:attached
 const current=()=>demand(start===frozen&&revision===count,'Something changed during the run. Please recheck.')
 const progress=i=>{current();rs('State','Running collision '+i+' of 365…')}
 try{
   if(key==='save'){
      chosen=currentFile==='pal'&&program?program:live.builtIn('pal')
      clip=await readText('runTrace',262144)
      rv('Trace').value=''
   }else if(key==='local'){
      const f=rv('File').files[0]
      chosen=program=null;currentFile=''
      demand(f&&f.size<=600000&&f.size>0,'Select the original room HTML or a small lastX module.')
      chosen=new Uint8Array(await f.arrayBuffer());rv('File').value=''
   }else if(key){
      chosen=live.builtIn(key)
   }
   current();demand(chosen,'Choose the program first.')
   rs('State',verify?'Rechecking the exact program and run…':'Checking the bytes and running the program…')
   const v=verify?await live.verify(start,chosen,await readText('runSaved',1500000),rv('Stamp').value.trim().toLowerCase(),progress,clip):await live.execute(start,chosen,progress,clip)
   const linkage=await matchReplay(v.body)
   current();program=chosen;attached=clip;rs('Link',linkage)
   currentFile=v.body.identity.key
   each('[data-vm]',b=>selected(b,b.dataset.vm===currentFile))
   renderProgram(v)
   rs('State',machineNames[currentFile]+' · '+v.body.identity.bytes.toLocaleString('en-US')+' bytes · '+small(v.body.identity.binary))
   if(verify){
     rs('Confirm','A fresh execution reproduced the entire saved run, including any counterexample.')
     vis('Confirm',true);rv('Confirm').scrollIntoView({block:'nearest'})
   }
 }catch(e){
    measured=null
    if(key){program=null;attached=null;currentFile='';rv('Trace').value='';rv('File').value='';each('[data-vm]',b=>selected(b,false))}
    stopped(e instanceof SyntaxError?'The saved data could not be read.':e.message)
 }finally{working=false;rv('Again').disabled=!program}
}
each('[data-vm]',b=>b.onclick=()=>runProgram(b.dataset.vm))
rv('TracePick').onclick=()=>{if(!working)rv('Trace').click()}
rv('Trace').onchange=()=>runProgram('save')
rv('Pick').onclick=()=>{if(!working)rv('File').click()}
rv('File').onchange=()=>runProgram('local')
rv('Again').onclick=()=>runProgram()
rv('Verify').onclick=()=>runProgram('',true)
rv('Prev').onclick=()=>pickProgram(focused-1)
rv('Next').onclick=()=>pickProgram(focused+1)
rv('Angle').oninput=()=>pickProgram(5+Number(rv('Angle').value))
rv('Select').onchange=()=>pickProgram(Number(rv('Select').value))
rv('StampPick').onclick=()=>rv('StampFile').click()
for(const k of ['Stamp','Saved','StampFile'])rv(k).oninput=unconfirm
rv('StampFile').onchange=async()=>{
   unconfirm();const ticket=revision
   rv('Stamp').value=''
   try{
     const s=(await readText('runStampFile',100)).trim()
     demand(revision===ticket&&/^[0-9a-f]{64}$/.test(s),'Choose the corresponding fingerprint again.')
     rv('Stamp').value=s
   }catch(e){rs('Error',e.message);vis('Error',true)}
   finally{rv('StampFile').value=''}
}
rv('Save').onclick=()=>{if(measured)writeFile('PAL-run-'+measured.pin.slice(0,12)+'.json',measured.raw,'application/json')}
rv('Pin').onclick=()=>{if(measured)writeFile('PAL-run-'+measured.pin.slice(0,12)+'.txt',measured.pin+'\n')}
rv('Module').onclick=async()=>{
 if(!program||!measured)return
 const old=measured,picked=program
 const {wasm}=await live.select(picked)
 if(old===measured)writeFile('PAL-'+currentFile+'-'+measured.body.identity.binary.slice(0,10)+'.wasm',wasm,'application/wasm')
}
