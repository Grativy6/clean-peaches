const dt=traceTurns(DIFF,{asJson,demand,sha})
const de=k=>get('dv'+k),ds=(k,v)=>say('dv'+k,v),dv=(k,on)=>show('dv'+k,on)
let compared=null,activeLaw=null,goalUnit='rad',generation=0
function dvDirty(){
 generation++;dv('Msg',false);ds('Msg','')
}
function dvReset(){
 dvDirty();compared=null;activeLaw=null;dv('Panel',false)
 for(const k of ['File','Check','Stamp'])de(k).value=''
 de('Repeat').open=false
}
function dvNum(w){return Object.is(dt.value(w),-0)?'−0':String(dt.value(w))}
function diffWords(k,a,b){
 const el=de(k);el.replaceChildren()
 for(let i=0;i<a.length;i++)el.append(a[i]===b[i]?document.createTextNode(a[i]):mk('mark',a[i]))
}
function setAccuracy(unit){
 goalUnit=unit
 selected(de('Rad'),unit==='rad');selected(de('Deg'),unit==='deg')
 if(!activeLaw)return
 const {bound,exact,d,shared}=activeLaw
 const winner=bound?(unit==='rad'?bound.nearest:exact.atDegree):null
 de('Web').parentElement.classList.toggle('nearer',winner==='room')
 de('Rust').parentElement.classList.toggle('nearer',winner==='native')
 dv('CompareTarget',!!bound)
 if(bound){
   const result=winner==='room'?'The room':'Native Rust'
   const reference=unit==='rad'?'the number that actually reached the trig call':'the requested '+d.law.slice(5)+'° before conversion'
   ds('Choice',result+' is closer for '+reference+'. '+(exact.atDegree!==bound.nearest?'Switch the reference and the nearer value changes.':'Both references favor the same result on this turn.'))
 }
 ds('Bound',asJson({suppliedRadians:bound||shared||null,requestedDegrees:exact||null,rule:'Endpoints for the trig values are integers divided by 10^38. The final array compares x, y, z and position in that order.',proof:DIFF.proof.replay}))
}
function swapTrace(mask){
 if(!activeLaw?.d.swaps)return
 const {n,d,slot}=activeLaw
 each('[data-swap]',b=>selected(b,+b.dataset.swap===mask))
 const out=mask===0?d.output:d.swaps[mask-1]
 const lines=de('Outputs');lines.replaceChildren()
 const labels=['Velocity x','Velocity y','Velocity z','Final position']
 out.forEach((w,i)=>{
    const tr=mk('tr','',''+(w===n.end[i]?'':'delta'))
    for(const value of [labels[i],dvNum(w),dvNum(n.end[i]),w===n.end[i]?'Yes':'No'])tr.append(mk('td',value))
    lines.append(tr)
 })
 const corrected=mask===3||mask===slot-2
 ds('Recovery',!mask?(d.visible.length?'Try replacing just the '+d.first[0]+' result.':'The final readings already match. Only the earlier trace reveals this difference.'):
    corrected?'The changed value now matches. Every subsequent measured calculation and all four final readings agree with native Rust.':
    'This replaces the value that already agreed. The first difference survives and the four outputs stay unchanged.')
}
function traceCase(law){
 if(!compared)return
 const detail=dt.explain(law,compared.measured)
 activeLaw=detail
 const {n,d,slot,bound,shared,trig}=detail
 de('List').value=law
 each('[data-angle]',b=>selected(b,'turn:'+b.dataset.angle===law))
 const angle=law.slice(5)+'°',room=d.wasm,host=n.values
 const groups=[['Inputs',[0,1,2,5,6,7,8,9,10,11,12,13]],['Sine / cosine',[3,4]],
    ['Cosine scale',[14,15,16]],['First sum',[17,18,19]],['Sine scale',[20,21,22]],['Velocity',[23,24,25]]]
 de('Flow').replaceChildren()
 for(const [k,indices] of groups){
    const cuts=indices.filter(i=>room[i]!==host[i])
    const a=mk('div','',cuts.length?(k==='Sine / cosine'?'first':'unequal'):'')
    a.append(mk('strong',k),mk('span',cuts.length?(k==='Sine / cosine'?'First split':cuts.map(i=>'xyz'[(i-14)%3]).join(', ')+' differ'):'Same bits'))
    de('Flow').append(a)
 }
 ds('Step',angle+' · '+(bound?'First difference in '+trig:shared?'Both sines miss the nearest value':'Same results through the whole trace'))
 ds('Tag',bound?'One floating-point step':shared?'Same miss':'No split')
 const pos=slot??2
 for(const [which,a,b] of [['Web',room,host],['Rust',host,room]]){
    ds(which,dvNum(a[pos]));diffWords(which+'Bits',a[pos],b[pos])
 }
 const out=d.visible.map(k=>['velocity x','velocity y','velocity z','final position'][k])
 const lost=trig==='sine'?'All three sine products already round to identical values.':'Some scaled cosine values differ. Adding the centre rounds them back to the same values.'
 const changed=d.visible.length?'The difference reaches '+out.join(' and ')+'. '+(out.includes('final position')?'The final positions differ by 2⁻⁵² m. Both are exactly half their own horizontal velocity.':'The horizontal velocity and final position stay identical.'):lost
 ds('Path',bound?'Both builds used '+dvNum(room[2])+' radians and the same circle basis. '+changed:shared?
     'Both builds returned the same sine. For the actual radian input, the nearer binary64 value is '+dvNum(shared.nearby)+'. Agreement alone missed that.':
     'The number shown is the common radian input. All 26 measured stages and the four output words agree. This alone cannot prove correct rounding.')
 const paired=law==='turn:58'||law==='turn:328'
 dv('Twins',paired)
 if(paired){
    const low=dt.explain('turn:328',compared.measured)
    const high=dt.explain('turn:58',compared.measured)
    const mid=low.n.values[4]
    demand(mid===high.n.values[3]&&BigInt('0x'+low.d.wasm[4])+1n===BigInt('0x'+mid)&&BigInt('0x'+mid)+1n===BigInt('0x'+high.d.wasm[3]),'Paired example differs.')
    const target=law==='turn:58'?'328':'58'
    ds('Partner','Switch to '+target+'°')
    de('Partner').onclick=()=>{traceCase('turn:'+target);de('Twins').scrollIntoView({block:'center'})}
    de('Triplet').replaceChildren()
    for(const [who,k,b] of [['Room · cos 328°',low.d.wasm[4],law==='turn:328'],['Native · both',mid,false],['Room · sin 58°',high.d.wasm[3],law==='turn:58']]){
       const el=mk('div','',b?'active':'')
       el.append(mk('strong',who),mk('code',k.slice(0,-1)),mk('mark',k.slice(-1)))
       de('Triplet').append(el)
    }
    ds('TwinProof',DIFF.pairSource+'\n'+asJson(DIFF.pair.replay))
 }
 dv('Test',!!bound)
 setAccuracy(goalUnit)
 swapTrace(0)
 const table=de('Values');table.replaceChildren()
 const labels=['Input degrees','Radians per degree','Radians','Sine','Cosine']
 for(const kind of ['Centre','Cosine basis','Sine basis','Cosine product','First sum','Sine product','Velocity'])for(const c of 'xyz')labels.push(kind+' '+c)
 labels.push('Final position')
 labels.forEach((label,i)=>{
   const a=i===26?d.output[3]:room[i],b=i===26?n.end[3]:host[i]
   const tr=mk('tr','',a===b?'':i===slot?'initial':'delta')
   for(const value of [label,a,b,a===b?'Yes':'No'])tr.append(mk('td',value))
   table.append(tr)
 })
}
function displayTrace(receipt){
 compared=receipt
 const v=receipt.body.summary
 ds('Lead','All 1,095 responses match between the live room and its diagnostic copy. Comparing with the recorded native build reveals ten sine differences and eleven cosine differences. Five disappear before the velocity is written.')
 const stats=de('Stats');stats.replaceChildren()
 for(const [a,b] of [[v.traced,'Turns inspected'],[v.splits,'Trig results differ'],[v.visible,'Velocities differ'],[v.position,'Position differs']]){
    const el=mk('div');el.append(mk('b',String(a)),mk('span',b));stats.append(el)
 }
 const list=de('List');list.replaceChildren()
 const rows=receipt.measured,misses=DIFF.shared.map(t=>t.law)
 for(const [name,tests] of [
    ['Different velocities',rows.filter(r=>r.visible.length)],
    ['Disappeared in arithmetic',rows.filter(r=>r.first.length&&!r.visible.length)],
    ['Agreed but missed nearest',rows.filter(r=>misses.includes(r.law))],
    ['Other turns',rows.filter(r=>!r.first.length&&!misses.includes(r.law))]]){
    const g=document.createElement('optgroup');g.label=name+' ('+tests.length+')'
    for(const a of tests)g.append(new Option(a.law.slice(5)+'° · '+(a.first[0]||'same bits'),a.law))
    list.append(g)
 }
 const {differences,...meta}=receipt.body
 ds('Meta',asJson({...meta,trace:receipt.pin}))
 ds('Rule',DIFF.ruleSource+'\n'+asJson(DIFF.proof.replay))
 dv('Panel',true)
 traceCase('turn:328')
 de('Panel').scrollIntoView({block:'start'})
}
async function doTrace(verify=false){
 if(working||currentMode!=='program'||!frozen||editing)return
 if(!measured||measured.body.identity.kind!=='room'||measured.body.snapshot){
   if(verify)return
   await runProgram('pal')
 }
 if(working||!measured||measured.body.identity.kind!=='room'||measured.body.snapshot||currentMode!=='program')return
 const record=measured,request=frozen
 working=true;dvDirty()
 const next=generation
 const progress=async n=>{
   demand(measured===record&&next===generation&&request===frozen,'Trace inputs changed. Start the comparison again.')
   rs('State','Checking the calculation trace · '+n+' / 365')
 }
 de('Start').disabled=true;vis('Error',false)
 try{
   const report=verify?await dt.replay(record,await readText('dvFile',150000),de('Check').value.trim(),progress):await dt.diagnose(record,progress)
   await progress(365)
   rs('State','Diagnostic copy checked against the running room.')
   displayTrace(report)
   if(verify){
     ds('Msg','The saved trace reproduced with the same run and the same native reference.');dv('Msg',true)
     de('Msg').className='answer';de('Msg').scrollIntoView({block:'nearest'})
   }
 }catch(e){
    rs('State','No new trace was verified.')
    if(verify){
       ds('Msg','Saved trace rejected. '+e.message);de('Msg').className='answer warn';dv('Msg',true)
    }else{
       dvReset();rs('Error',e.message);vis('Error',true)
    }
 }finally{working=false;de('Start').disabled=false}
}
de('Start').onclick=()=>doTrace()
de('Jump').onclick=()=>doTrace()
de('See').onclick=()=>{
 if(measured&&activeLaw){
   pickProgram(measured.body.rows.findIndex(r=>r.label===activeLaw.d.law))
   rv('Top').scrollIntoView({block:'start'})
 }
}
de('List').onchange=()=>traceCase(de('List').value)
each('[data-angle]',b=>b.onclick=()=>traceCase('turn:'+b.dataset.angle))
each('[data-swap]',b=>b.onclick=()=>swapTrace(+b.dataset.swap))
for(const [k,d] of [['Next',1],['Prev',-1]])de(k).onclick=()=>{
 const z=de('List'),n=z.options.length
 traceCase(z.options[(z.selectedIndex+d+n)%n].value)
}
de('Rad').onclick=()=>setAccuracy('rad')
de('Deg').onclick=()=>setAccuracy('deg')
de('Save').onclick=()=>{if(compared)writeFile('first-difference-'+compared.pin.slice(0,12)+'.json',compared.raw,'application/json')}
de('Pin').onclick=()=>{if(compared)writeFile('first-difference-'+compared.pin.slice(0,12)+'.txt',compared.pin+'\n')}
de('Again').onclick=()=>doTrace(true)
for(const k of ['File','Stamp','Check'])de(k).oninput=dvDirty
de('StampPick').onclick=()=>de('Stamp').click()
de('Stamp').onchange=async()=>{
 dvDirty();de('Check').value=''
 const next=generation
 try{
   const file=(await readText('dvStamp',120)).trim()
   demand(next===generation&&/^[a-f0-9]{64}$/.test(file),'Choose a matching trace fingerprint.')
   de('Check').value=file
 }catch(e){ds('Msg',e.message);dv('Msg',true);de('Msg').className='answer warn'}
 finally{de('Stamp').value=''}
}
