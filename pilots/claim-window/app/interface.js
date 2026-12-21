const $=id=>document.getElementById(id)
const set=(id,t)=>{$(id).textContent=t}
const node=(tag,cls,t)=>{const a=document.createElement(tag);if(cls)a.className=cls;if(t!==undefined)a.textContent=t;return a}
const linkButton=(t,handler)=>{const b=node('button','link',t);b.type='button';b.onclick=handler;return b}
const pressed=(el,state)=>el.setAttribute('aria-pressed',String(state))
const statusMsg=(t='',warn=false)=>{set('status',t);$('status').classList.toggle('alert',warn)}
function svgMaker(id){
 const host=$(id)
 host.replaceChildren()
 return (name,props,label)=>{
   const e=document.createElementNS('http://www.w3.org/2000/svg',name)
   for(const [k,v] of Object.entries(props))e.setAttribute(k,v)
   if(label!==undefined)e.textContent=label
   host.appendChild(e)
   return e
 }
}

// Coordinates in millimetres. The sign controls the supplied normal's
// depth orientation. The drawing function receives only projected centers.
function frame(k,s){
 const ms=k*8,dt=Math.max(0,ms-500)
 const a=ms<500?[-3250+4.5*ms,-1000,-s*500]:[-1000+2.5*dt,-1000-2*dt,-s*(500+dt)]
 const b=[2*dt,2*dt,s*dt]
 return {a,b}
}
const track=s=>Array.from({length:126},(_,i)=>{const {a,b}=frame(i,s);return [a[0],a[1],b[0],b[1]]})
const plus=track(1),minus=track(-1)
const movieEqual=plus.every((r,i)=>r.every((n,j)=>n===minus[i][j]))
let count=1,sign=0,guess=null,running=null
function drawTrack(){
 const k=+$('time').value,series=plus,d=svgMaker('movie')
 const X=v=>326+v*.081,Y=v=>117-v*.081
 for(let x=-3;x<=1;x++){
   d('line',{x1:X(x*1000),x2:X(x*1000),y1:14,y2:279,stroke:x?'#28514c':'#457670'})
   d('text',{x:X(x*1000),y:296,'text-anchor':'middle',class:'axis'},x+'')
 }
 for(let y=-2;y<=1;y++){
   d('line',{x1:25,x2:466,y1:Y(y*1000),y2:Y(y*1000),stroke:y?'#28514c':'#457670'})
   d('text',{x:12,y:Y(y*1000)+4,'text-anchor':'middle',class:'axis'},y+'')
 }
 d('text',{x:466,y:295,'text-anchor':'end',class:'axis'},'x · m')
 d('text',{x:6,y:19,class:'axis'},'y')
 for(const [idx,color,title] of [[0,'#ffb376','A · Copper'],[2,'#94dffd','B · Blue']]){
    const path=series.slice(0,k+1).map(row=>[X(row[idx]),Y(row[idx+1])])
    if(k>0)d('polyline',{points:path.map(x=>x.join(',')).join(' '),fill:'none',stroke:color,'stroke-width':2.3,'stroke-linecap':'round'})
    for(let j=0;j<path.length;j+=5)d('circle',{cx:path[j][0],cy:path[j][1],r:2.6,fill:color})
    const [x,y]=path.at(-1)
    d('circle',{cx:x,cy:y,r:8,fill:color,stroke:'#0d3433','stroke-width':2})
    const positionRight=idx===0&&(x<155||x>248&&x<370)
   const top=idx===0&&x>248?y-18:y-13
   d('text',{x:positionRight?x+12:x-13,y:top,'text-anchor':positionRight?'start':'end',fill:color},title)
 }
 set('stamp',8*k+' ms');set('tick','Tick '+k+' / 125')
 $('movie').setAttribute('aria-label','Front projection in millimetres. Copper center '+series[k].slice(0,2).join(', ')+'. Blue center '+series[k].slice(2).join(', ')+'.')
}
function stopReplay(){
 if(running!==null)cancelAnimationFrame(running)
 running=null;set('play','▶ Play')
}
function play(){
 if(running!==null){stopReplay();return}
 let k=+$('time').value
 if(k>=125)k=0
 const t=performance.now()
 set('play','Ⅱ Pause')
 function step(now){
   const v=Math.min(125,k+Math.floor(Math.max(0,now-t)/32))
   $('time').value=v
   drawTrack()
   if(v>=125){stopReplay();return}
   running=requestAnimationFrame(step)
 }
 running=requestAnimationFrame(step)
}
function gotoTick(k){stopReplay();$('time').value=k;drawTrack()}
function people(){
 const d=svgMaker('strip'),x=i=>14+27*i
 let shared=0,total=0
 for(let i=0;i<17;i++){
   for(let j=i+1;j<17;j++){
     const a=count===1?'S1':'S'+(i+1),b=count===1?'S1':'S'+(j+1)
     const result=sourceCheck({answers_match:true,roots:[...new Set([a,b])],links:[{child:'A',sources:[a]},{child:'B',sources:[b]}]})
     total++;shared+=Number(result.overlap==='shared')
   }
   d('path',{d:'M '+x(i)+' 21 L '+(count===1?x(8):x(i))+' 57',stroke:'#8ea99e','stroke-width':1.5,fill:'none'})
   d('circle',{cx:x(i),cy:15,r:6.7,fill:'#196652'})
 }
 for(let i=0;i<17;i++)if(count===17||i===8){
   d('rect',{x:x(i)-7,y:54,width:14,height:13,rx:3,fill:'#c56a32'})
 }
 $('strip').setAttribute('aria-label','17 reports from '+count+' camera sources.')
 set('sources',count);set('possible',sign?1:2)
 pressed($('one'),count===1);pressed($('many'),count===17)
 set('relation',shared?'All '+total+' pairs of reports lead to the same clip. Repeating the answer supplies no second observation.':
   'All '+total+' pairs trace to separate cameras in this example. Every camera still measures only x and y.')
 document.querySelectorAll('[data-sign]').forEach(b=>pressed(b,+b.dataset.sign===sign))
 const message=sign>0?'Toward · +1 m/s':sign<0?'Away · −1 m/s':'Unresolved · both directions fit'
 const body=sign?'Blue started at rest. Its depth speed changes by '+(sign===1?'+1':'−1')+' N·s ÷ 1 kg. The front tracks stay identical. '+(sign>0?'The draft guessed right, but its stated reason was insufficient.':'The same front evidence now accompanies the opposite answer.'):
 'A depth reading would settle the sign for these two possible runs. Counting more front views cannot replace that reading.'
 $('sensor').replaceChildren(node('strong','',message),node('p','',body))
 $('sensor').classList.toggle('warn',!sign)
 set('traceCheck',movieEqual?'Checked here with integer millimetres. Both balls have identical x,y coordinates on all 126 ticks.':'The two projected tracks differ. Recheck the model.')
 for(const b of document.querySelectorAll('[data-guess]'))pressed(b,guess!==null&&+b.dataset.guess===guess)
 const open='The front records fit both directions. Try the sensor below.'
 set('feedback',guess===null?'Make your own call. The question is about motion after impact.':
    guess===sign?(sign?'That agrees with the additional sensor. The reports alone cannot give that answer.':'Exactly. '+open):
      sign?'The sensor supplies a direction for this run. Inspect the arithmetic below.':open)
}
$('play').onclick=play
$('time').oninput=()=>gotoTick(+$('time').value)
$('t62').onclick=()=>gotoTick(62);$('t63').onclick=()=>gotoTick(63)
$('one').onclick=()=>{count=1;people()};$('many').onclick=()=>{count=17;people()}
for(const k of ['guess','sign'])for(const b of document.querySelectorAll('[data-'+k+']'))b.onclick=()=>{
 if(k==='sign'){sign=+b.dataset.sign;guess=null}
 else guess=+b.dataset.guess
 people()
}
$('reset').onclick=()=>{sign=0;count=1;guess=null;gotoTick(125);people()}
window.addEventListener('pagehide',stopReplay)

let doc=demoCase(),which='S2',label='Fictional practice case',undo=[],redo=[],dirty=false
function tab(id){
 stopReplay()
 for(const b of document.querySelectorAll('[data-tab]')){
  const k=b.dataset.tab
  $(k).hidden=(k!==id);pressed(b,k===id)
 }
 statusMsg()
 window.scrollTo(0,0)
}
for(const b of document.querySelectorAll('[data-tab],[data-go]'))b.onclick=()=>tab(b.dataset.tab||b.dataset.go)
const selected=()=>doc.records.find(r=>r.id===which)
const state=()=>({data:doc,id:which})
function commit(next,id=which){
 validate(next)
 undo.push(state());if(undo.length>40)undo.shift()
 redo=[];dirty=true;doc=next;which=id;render()
}
function restore(s){
 doc=s.data;which=s.id;dirty=true;render()
}
function replace(next,kind,changed){
 validate(next)
 doc=next;label=kind;dirty=changed;undo=[];redo=[]
 which=doc.records[0]?.id||''
 if(kind==='Fictional practice case')which='S2'
 $('left').replaceChildren();$('right').replaceChildren()
 render();window.scrollTo(0,0)
}
function jump(k){
 which=k;focusRow()
 for(const b of $('entries').children)pressed(b,b.dataset.key===k)
 if(innerWidth<=855)$('focusEntry').scrollIntoView({block:'start'})
}
const tagList=a=>a.length?a.join(', '):'none'
function focusRow(){
 const r=selected()
 $('focusEntry').hidden=!r
 if(!r){
   for(const k of ['focusKind','chosen','words','caveat','sealState','digest','localMatch','pathSummary','graphList'])set(k,'')
   return
 }
 set('focusKind',r.id+' · '+KINDS[r.kind])
 set('chosen',r.title)
 set('words',r.note)
 set('caveat',r.limit?'Limit · '+r.limit:'No qualification recorded.')
 $('editRow').disabled=!!r.seal
 $('secret').hidden=r.kind!=='private'
 $('digest').hidden=!r.seal
 $('match').hidden=!r.seal;$('attach').hidden=!!r.seal
 set('digest',r.seal)
 set('sealState',r.seal?'A commitment was supplied. It binds the question, this entry’s public description and a file. Its contents have not been checked here. Linked text is locked. Remove the entry to retire the commitment in this copy.':'This is a declaration only. The document is absent from the public record.')
 set('localMatch','')
 const {paths,table}=evidence(doc)
 const path=paths[r.id]
 const flags=[]
 if(r.kind==='check')flags.push('This is listed as a direct observation. Inspect the cited work before relying on the label.')
 if(path.roots.length&&r.kind!=='check')flags.push('Listed original checks · '+tagList(path.roots)+'.')
 if(path.gaps.length)flags.push('Missing or withheld trail · '+tagList(path.gaps)+'.')
 if(path.loops.length)flags.push('Circular citations · '+path.loops.join('  /  ')+'.')
 if(path.blocked.length)flags.push('An endorsement or proposal is a point of view. It supplies no additional observation.')
 if(r.kind==='report'&&path.changes.length)flags.push('The answer differs upstream at '+tagList(path.changes)+'. Find what new evidence, if any, justifies the change.')
 if(r.kind==='report'&&!r.parents.length)flags.push('No source is listed for this report.')
 if(r.kind==='report'&&path.aligned)flags.push('The listed answers agree along this path. Check what each source actually observed.')
 set('pathSummary',flags.join(' '))
 const blocks=$('graphList')
 blocks.replaceChildren()
 if(path.visited.length>1)blocks.append(node('span','label','Follow each citation'))
 for(const id of path.visited){
    const entry=table.get(id)
    if(!entry.parents.length&&id===r.id)continue
    const box=node('div')
    box.append(linkButton(entry.id+' · '+entry.title,()=>jump(id)))
    if(entry.parents.length)box.append(node('p','note','Cites '+entry.parents.join(', ')))
    box.append(node('p','note literal',KINDS[entry.kind]+' · '+WORDS[entry.answer]))
    if(id!==r.id)box.append(node('p','note literal',entry.note))
    if(entry.limit)box.append(node('p','note literal','Limit · '+entry.limit))
    blocks.append(box)
 }
}
function compare(){
 const first=$('left').value,second=$('right').value
 const o=$('comparison')
 o.classList.add('warn')
 if(!first||!second||first===second){
   o.textContent='Select two different reports or original checks. Endorsements and proposals stay in the source map.'
   set('wire','No pair selected.');return
 }
 const {table,compare:pair,paths}=evidence(doc)
 const {result,graph,qualifies}=pair(first,second)
 const a=table.get(first),b=table.get(second)
 const shared=result.overlap==='shared'
 const answers=a.answer==='open'||b.answer==='open'?'At least one entry leaves the question unresolved.':
      a.answer!==b.answer?'The answers conflict.':'Both entries give the same answer.'
 const message=shared?'These paths meet at '+result.common_nodes.join(', ')+'.':
       result.overlap==='open'?'The path is incomplete. A missing link could connect them.':
       'There is no common source on the paths entered here.'
 const limitations=(!paths[first].aligned||!paths[second].aligned)?' Inspect any shifts in answer, opinion, gaps or loops before treating these as matching checks.':''
 const main=qualifies?'Two matching paths on this map':shared?'Shared source history':result.overlap==='open'?'Provenance unresolved':'No second matching finding established'
 o.replaceChildren(node('strong','',main),node('p','',answers+' '+message+limitations),node('p','note','A declaration is not authentication. Different paths can still share a method, an assumption or a blind spot.'))
 o.classList.toggle('warn',!qualifies)
 set('wire',JSON.stringify({A:first,B:second,graph,result,aligned_matching_paths:qualifies},null,2))
}
function render(){
 const z=audit(doc)
 set('origin',label+' · '+(dirty?'Edited here':'In this tab'))
 set('caseTitle',doc.question)
 set('entryCount',doc.records.length+' / 32 entries')
 set('sourcesTotal',z.originals.length);set('reportsTotal',doc.records.filter(r=>r.kind==='report').length);set('withheldTotal',z.withheld.length)
 set('findings','Supporting checks · '+z.supports.length+'  /  Challenging checks · '+z.challenges.length+'  /  Unresolved checks · '+z.inconclusive.length+'. These are counts of declared observations.')
 set('qualifications',(z.changed.length?'Answer differs along the path · '+tagList(z.changed)+'. ':'')+(z.open_paths.length?'Gaps, withheld sources or loops · '+tagList(z.open_paths)+'. ':'')+'No opinion or proposal is counted as a check.')
 set('decisionView',doc.decision||'No decision recorded.')
 set('changeView',doc.change||'What evidence could distinguish the possibilities?')
 set('altView',doc.alternative||'No competing explanation proposed yet.')
 $('history').disabled=!undo.length
 $('again').disabled=!redo.length
 $('add').disabled=$('reply').disabled=doc.records.length>=32
 if(!selected())which=doc.records[0]?.id||''
 const items=$('entries')
 const scroll=items.scrollTop
 items.replaceChildren()
 if(!doc.records.length)items.append(node('p','note','Start with one claim or observation. Add the links as you find them.'))
 for(const r of doc.records){
    const btn=node('button','entry')
    btn.dataset.key=r.id;pressed(btn,r.id===which)
    const head=node('span','part')
    const flag=r.kind==='private'?(r.seal?'Commitment':'Declared'):WORDS[r.answer]
    head.append(node('span','',r.id+' · '+KINDS[r.kind]),node('span','pill'+(r.answer==='open'||r.answer==='no'||r.kind==='private'?' rust':''),flag))
    btn.append(head,node('span','name',r.title))
    if(r.parents.length)btn.append(node('span','note','Cites '+r.parents.join(', ')))
    btn.onclick=()=>jump(r.id)
    items.append(btn)
 }
 items.scrollTop=scroll
 focusRow()
 const choices=doc.records.filter(r=>canAnswer(r.kind))
 for(const [slot,want] of [['left','S2'],['right','S3']]){
   const sel=$(slot),cur=sel.value
   sel.replaceChildren(...choices.map(r=>new Option(r.id+' · '+r.title,r.id)))
   const fallback=slot==='left'?choices[0]:choices.find(r=>r.id!==$('left').value)
   sel.value=choices.find(r=>r.id===cur)?.id||choices.find(r=>r.id===want)?.id||fallback?.id||''
 }
 if($('left').value===$('right').value&&choices.length>1)$('right').value=choices.find(r=>r.id!==$('left').value).id
 compare()
}
$('left').onchange=compare;$('right').onchange=compare
$('history').onclick=()=>{if(undo.length){redo.push(state());restore(undo.pop());statusMsg('Last edit undone.')}}
$('again').onclick=()=>{if(redo.length){undo.push(state());restore(redo.pop());statusMsg('Last edit restored.')}}

const modal=$('modal')
let submitAction=null,modalToken=0
function hide(){
 modalToken++
 modal.close()
 submitAction=null
 $('editor').reset()
 for(const id of ['kind','alt','change','decision'])$(id).disabled=false
 for(const k of ['privateCode','code','opening','localFile','import','expect'])$(k).value=''
 for(const k of ['matchResult','problem','copied','ask','finger'])set(k,'')
 $('parents').replaceChildren()
}
function show(title,panel,button,action){
 statusMsg()
 set('modalTitle',title);set('problem','')
 for(const id of ['questionFields','rowFields','privateFields','textFields','reopenFields'])$(id).hidden=panel!==id
 $('ask').hidden=!!panel
 $('submit').hidden=!button
 $('submit').disabled=false
 set('submit',button||'')
 set('close','Cancel')
 submitAction=action
 modalToken++
 modal.showModal()
 modal.scrollTop=0
}
modal.addEventListener('cancel',e=>{e.preventDefault();hide()})
$('close').onclick=hide
$('editor').onsubmit=async e=>{
 e.preventDefault()
 if(!submitAction||$('submit').disabled)return
 const token=modalToken
 set('problem','')
 $('submit').disabled=true
 try{
   const done=await submitAction(token)
   if(token===modalToken&&done!==false)hide()
 }catch(err){
   if(token===modalToken)set('problem',err.message||'Could not process this item.')
 }finally{if(token===modalToken)$('submit').disabled=false}
}
function consent(title,body,button,ok){
 set('ask',body)
 show(title,null,button,ok)
}
function changeCase(isNew){
 const draft=isNew?newCase():doc
 for(const [k,value] of Object.entries({question:draft.question,alt:draft.alternative,change:draft.change,decision:draft.decision}))$(k).value=value
 const locked=draft.records.some(r=>r.seal)
 $('question').readOnly=locked
 $('resetLabels').checked=false
 const changesMeaning=()=>!isNew&&!locked&&$('question').value.trim()!==draft.question.trim()&&
     !!(draft.records.length||draft.decision||draft.change||draft.alternative)
 const warn=()=>{
   const reset=changesMeaning()
   $('movecaution').hidden=!reset
   for(const k of ['alt','change','decision'])$(k).disabled=reset
 }
 $('question').oninput=warn;warn()
 set('locked',locked?'The exact question is bound to a file commitment. Remove the committed entry or start another case to change the question.':
   (isNew?'Starting a case replaces this tab’s current work and undo history. Save a record first if you need it. ':'')+'The question and notes are public fields. Anyone with the record can read them.')
 show(isNew?'New case':'Your question & decision','questionFields',isNew?'Start this case':'Apply changes',()=>{
   const next={...draft,question:locked?draft.question:$('question').value.trim(),alternative:$('alt').value.trim(),change:$('change').value.trim(),decision:$('decision').value.trim()}
   if(changesMeaning()){
     assertOK($('resetLabels').checked,'Confirm the changed question first. The existing labels and decision cannot be carried silently.')
     next.records=draft.records.map(x=>canAnswer(x.kind)?{...x,answer:'open'}:x)
     next.alternative=next.change=next.decision=''
   }
   if(isNew)replace(next,'Your case',true)
   else commit(next)
 })
 $(locked?'alt':'question').focus()
}
$('newCase').onclick=()=>changeCase(true)
$('editCase').onclick=$('editAgain').onclick=()=>changeCase(false)
$('demo').onclick=()=>consent('Load the fictional example?','This replaces the case and clears undo history. Save your work first if you need it.','Load example',()=>replace(demoCase(),'Fictional practice case',false))
$('forget').onclick=()=>consent('Clear your case from this page?', 'This clears the entries, notes and edit history in this tab. Downloaded copies and the clipboard are outside this page.','Clear my case',()=>{
 replace({question:'What would you like to check?',alternative:'',change:'',decision:'',records:[]},'Empty case',false)
 statusMsg('Case cleared. Use New case to start again.')
})
const help={
 check:'A distinct observation or calculation, described in your own words. A new publisher of the same result belongs under Report.',
 report:'State what the report concludes, then link its inputs. Leave citations empty if the source is unknown.',
 opinion:'Record who agreed and with what. Endorsements are excluded from the observation count.',
 proposal:'Describe the action someone wants taken. Even agreement on evidence may leave this choice open.',
 gap:'Name the missing link without guessing what it would say.',
 private:'Give a safe public description only. The private file stays out of the record. You may make a commitment after saving the entry.'
}
for(const [k,v] of Object.entries(KINDS))$('kind').add(new Option(v,k))
function updateKind(){
 const k=$('kind').value
 set('kindHelp',help[k])
 $('position').hidden=!canAnswer(k);$('links').hidden=!canLink(k)
}
$('kind').onchange=updateKind
function editRow(r,ai=false){
 if(r?.seal)return
 const id=r?.id||Array.from({length:32},(_,i)=>'S'+(i+1)).find(k=>!doc.records.some(x=>x.id===k))
 if(!id)return
 $('name').value=ai?'AI reading · unverified':r?.title||''
 $('kind').value=ai?'report':r?.kind||'check'
 $('kind').disabled=ai
 $('answer').value=r&&canAnswer(r.kind)?r.answer:'open'
 $('detail').value=r?.note||''
 $('limit').value=ai?'This reader used the listed inputs. Check new citations separately.':r?.limit||''
 $('parents').replaceChildren()
 for(const entry of doc.records.filter(p=>p.id!==id)){
    const l=node('label'),c=node('input')
    c.type='checkbox';c.value=entry.id;c.checked=r?.parents.includes(entry.id)||false
    l.append(c,document.createTextNode(entry.id+' · '+entry.title))
    $('parents').append(l)
 }
 if(!$('parents').childElementCount)$('parents').append(node('p','note','Add another entry first or leave the trail open.'))
 updateKind()
 if(ai)set('kindHelp','Paste a short answer as plain text. Select the actual inputs below. This creates a report. A new check needs its own inspectable evidence.')
 show(ai?'Bring back a reply':r?'Edit '+id:'Add '+id,'rowFields','Save entry',()=>{
   const k=$('kind').value
   const next=row(id,$('name').value.trim(),k,canAnswer(k)?$('answer').value:'none',$('detail').value.trim(),$('limit').value.trim(),
     canLink(k)?[...$('parents').querySelectorAll(':checked')].map(el=>el.value):[])
   commit({...doc,records:r?doc.records.map(x=>x.id===id?next:x):doc.records.concat(next)},id)
   statusMsg('Saved in this tab. Review the record before sharing.')
 })
 $(ai?'detail':'name').focus()
}
$('reply').onclick=()=>editRow(null,true)
$('add').onclick=()=>editRow()
$('editRow').onclick=()=>editRow(selected())
$('dropRow').onclick=()=>{
 const r=selected()
 if(!r)return
 const referenced=doc.records.some(x=>x.parents.includes(r.id))
 const effect=referenced?'Citations to this entry will stay in place with an explicit missing source.':'This removes the entry from the current record.'
 consent('Remove '+r.id+'?',effect+' Earlier downloaded copies will not change. Undo is available in this tab.',referenced?'Replace with gap':'Remove',()=>{
  const records=referenced?doc.records.map(x=>x.id===r.id?row(x.id,'Missing entry','gap','none','An earlier citation pointed here. Its contents were removed.'):x):doc.records.filter(x=>x.id!==r.id)
  commit({...doc,records})
 })
}
function writeFile(name,data,type='text/plain;charset=utf-8'){
 const url=URL.createObjectURL(new Blob([data],{type}))
 const a=document.createElement('a')
 a.href=url;a.download=name;document.body.append(a);a.click();a.remove()
 setTimeout(()=>URL.revokeObjectURL(url),30000)
}
async function fingerprint(bytes){
 assertOK(globalThis.crypto?.subtle,'This browser cannot check a fingerprint offline.')
 return hex(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)))
}
function textPanel(ai){
 set('textInfo',ai?'This is the exact prompt you can choose to copy. Edit out sensitive information first. No model has been contacted. A model’s suggested source must be checked before you add it.':
    'Every field shown here is public, including your notes and decision. Openings and attached file bytes are excluded. The audit is unsigned. Reopening recomputes it from these entries.')
 set('codeLabel',ai?'Editable second-reader prompt':'Public record · JSON')
 $('code').value=ai?auditBrief(doc):JSON.stringify(receipt(doc),null,2)
 $('code').readOnly=!ai
 set('copied','')
 set('download',ai?'Save prompt as text':'Save public record')
 $('download').onclick=()=>{
    writeFile(ai?'second-reader.txt':'claim-window.json',$('code').value,ai?'text/plain;charset=utf-8':'application/json')
    set('copied','Download requested. Keep the original if you want to compare later revisions.')
 }
 $('copy').onclick=async()=>{
    const id=modalToken
    try{
     await navigator.clipboard.writeText($('code').value)
     if(modalToken===id)set('copied','Copied the displayed text.')
    }catch{
     if(modalToken===id){$('code').focus();$('code').select();set('copied','Selected. Use your browser’s Copy command.')}
    }
 }
 show(ai?'Ask for a second reading':'Review what leaves this tab','textFields',null,null)
 set('close','Close')
 $('fingerBox').hidden=ai
 if(!ai){
   const t=modalToken
   set('finger','Computing…')
   fingerprint(new TextEncoder().encode($('code').value)).then(hash=>{
     if(t===modalToken)set('finger',hash)
   }).catch(()=>{if(t===modalToken)set('finger','Unavailable in this browser. The record can still be downloaded.')})
 }
}
$('assist').onclick=()=>textPanel(true)
$('save').onclick=()=>textPanel(false)
$('openReceipt').onclick=()=>{
 $('import').value=''
 show('Reopen a public record','reopenFields','Check & open',async token=>{
    const file=$('import').files[0]
    assertOK(file&&file.size<=2*1024*1024,'Select a public JSON file up to 2 MiB.')
    const wanted=$('expect').value.trim().toLowerCase()
    const bytes=await file.arrayBuffer()
    if(wanted){
      assertOK(/^[a-f0-9]{64}$/.test(wanted),'Use the separate 64-character SHA-256 fingerprint.')
      assertOK(await fingerprint(bytes)===wanted,'Fingerprint mismatch. The selected bytes differ. The current case was kept.')
    }
    if(token!==modalToken)return false
    const data=new TextDecoder('utf-8',{fatal:true}).decode(bytes)
    let v
    try{v=JSON.parse(data)}catch{throw Error('This file is not valid JSON. Nothing was loaded.')}
    replace(reopen(v),'Reopened public record',false)
    statusMsg('Audit recomputed and matched. '+(wanted?'The supplied fingerprint also matched. ':'No previous fingerprint was compared. ')+'The author, record history and statements still require evidence.')
 })
}
function privateDialog(comparing){
 const r=selected()
 if(!r||r.kind!=='private'||!!r.seal!==comparing)return
 $('localFile').value='';$('opening').value='';$('privateCode').value=''
 $('openingLabel').hidden=!comparing;$('fileLabel').hidden=false;$('made').hidden=true;set('matchResult','')
 set('privacyInfo',comparing?'Select the original bytes and enter the saved opening. Compare against a public record you already trust. The result stays in this dialog.':
  'Choose a local file. A new random opening and the file contents produce one public commitment bound to this question and description. Keep the opening private. Without it, a later match cannot be checked.')
 show(comparing?'Compare privately':'Commit to a private file','privateFields',comparing?'Compare here':'Generate commitment',async token=>{
    const f=$('localFile').files[0]
    assertOK(f,'Select a file first.')
    assertOK(globalThis.crypto?.getRandomValues,'Local randomness unavailable. No file was attached.')
    const opening=comparing?$('opening').value.trim().toLowerCase():hex(crypto.getRandomValues(new Uint8Array(32)))
    const tag=await fileTag(doc.question,r,f,opening)
    if(modalToken!==token||selected()!==r)return false
    if(comparing){
      set('matchResult',tag===r.seal?'Match. These exact bytes and this opening agree with this commitment. Their meaning and origin still need evidence.':'No match. The file, opening, public question, description or saved commitment differs.')
      $('opening').value='';$('localFile').value=''
    }else{
      commit({...doc,records:doc.records.map(x=>x===r?{...r,seal:tag}:x)})
      $('privateCode').value=opening
      $('made').hidden=false;$('submit').hidden=true;submitAction=null
      $('fileLabel').hidden=true;$('localFile').value=''
      set('matchResult','The public case now contains only the commitment and the fields you wrote. Save the opening separately before closing.')
    }
    set('close','Close')
    return false
 })
}
$('saveOpening').onclick=()=>writeFile('PRIVATE-opening.txt',$('privateCode').value)
$('attach').onclick=()=>privateDialog(false)
$('match').onclick=()=>privateDialog(true)
people()
drawTrack()
render()

function showSource(){
 const tag='// --- '+$('viewLogic').value+' ---'
 const raw=$('logic').textContent.split('\n'+tag+'\n')[1]
 set('sourceCode',raw?raw.split('\n// --- ')[0].trim():'This section is unavailable.')
}
$('sourceDetails').ontoggle=()=>{if($('sourceDetails').open)showSource()}
$('viewLogic').onchange=showSource
