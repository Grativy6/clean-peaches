;(()=>{
const desk=domainDesk(PACKET,LIBRARY,DOMAIN.certs,DOMAIN.circle,{demand,sha,asJson,compareScope,compareLean,inspectLean})
const get=k=>$(k),show=(k,yes)=>{get(k).hidden=!yes},say=(k,v)=>{get(k).textContent=v}
const each=(s,f)=>document.querySelectorAll(s).forEach(f),selected=(b,v)=>b.setAttribute('aria-pressed',String(v))
const mk=(t,v='',cl='')=>{const a=document.createElement(t);a.textContent=v;a.className=cl;return a}
const originals=new WeakMap()
const txt=id=>{
 const el=get(id), saved=originals.get(el)
 return saved&&el.value===saved.visible?saved.source:el.value
}
const value=(id,v)=>{
 const el=get(id)
 el.value=v
 if(el.tagName==='TEXTAREA'&&typeof v==='string'&&el.value!==v)originals.set(el,{source:v,visible:el.value})
 else originals.delete(el)
}
for(const id of ['dPurpose','dNote','fInput','laterPurpose']){
 get(id).addEventListener('input',()=>{
    const el=get(id),hold=originals.get(el)
    if(hold&&hold.visible!==el.value)originals.delete(el)
 })
}
const md=desk.regions
const label=d=>md[d].name
const small=h=>h.slice(0,10)+'…'+h.slice(-6)
let frozen=null,result=null,choice='',editing=false,working=false,currentMode='dCurrent'
function err(message){
  say('dError',message);show('dError',!!message)
  if(message)get('dError').scrollIntoView({block:'nearest'})
}
function mode(id){
 currentMode=id
 for(const item of ['dCurrent','dOpen','dLab'])selected(get(item),item===id)
 const sealed=frozen&&!editing
 show('dmAsk',id==='dCurrent'&&!sealed);show('dmLocked',id==='dCurrent'&&sealed)
 show('dmExecution',id==='program');show('dmFormula',id==='equation');show('dmRestore',id==='dOpen');show('dmExplore',id==='dLab')
 say('dmTitle',id==='dOpen'?'Reopen the original':id==='dLab'?'A test that can miss':sealed?'Your promise on the '+(frozen.spec.domain==='space'?'whole space':frozen.spec.domain):'Where must the promise hold?')
 say('dmLead',id==='dOpen'?'Check against the fingerprint you kept before sending the request.':id==='dLab'?'Room A found a formula that passes every point on the old slider. Here is how to find the gap.':sealed?'Save the request and fingerprint separately before sharing your brief. The choice stays fixed while you compare returns.':'You decide which inputs matter before handing off the work. Freeze the request, then run a program, inspect a proof or check a formula.')
 err('')
}
function listen(name,fn,event='click'){
 get(name).addEventListener(event,async()=>{
    if(working)return
    working=true;err('')
    get('domains').setAttribute('aria-busy','true')
    try{await fn()}catch(e){err(e.message||'Please check the file.')}finally{
       get('domains').removeAttribute('aria-busy');working=false
    }
 })
}
for(const k of ['dCurrent','dOpen','dLab'])listen(k,()=>mode(k))
function choose(id){
 choice=id
 each('[data-need]',b=>selected(b,b.dataset.need===choice))
 get('dFreeze').disabled=!choice
 say('dGuide',choice?'Required for every input in this set. '+md[choice].meaning:'Choose a domain. There is no default.')
}
each('[data-need]',b=>b.onclick=()=>{if(!working&&(!frozen||editing))choose(b.dataset.need)})
let previousReceipt=null
function clearResult(){
 previousReceipt=null
 show('dEarlier',false)
 get('dEarlier').open=false
 for(const k of ['dEarlierChoice','dEarlierNote','dEarlierPin'])say(k,'')
 resetExtension()
 result=null;show('dReport',false);show('dVerified',false)
 say('dVerified','');say('dLoad','')
 value('dDecision','undecided');value('dNote','')
 each('[data-run]',b=>selected(b,false))
 get('dProof').open=false;get('dSources').replaceChildren()
 for(const k of ['dEvidence','dReason','dVerdict','dWitness','dFormula'])say(k,'')
}
function activate(q){
 forgetRun(true);clearResult();frozen=q;editing=false
 const s=q.spec
 say('dShort',small(q.id));say('dNeedTitle',label(s.domain))
 say('dNeedText',s.meaning+' Keep x / 2 here, all 55 statements and the other 23 definitions.')
 say('dMemo',s.purpose)
 show('dMemo',!!s.purpose)
 say('dText',asJson(s)+'\nRequest SHA-256\n'+q.id)
 for(const id of ['dPinInput','dFile','dReceiptFile','dReceiptExpected','dRaw'])value(id,'')
 get('dRecheck').open=false
 mode('dCurrent');window.scrollTo(0,0)
}
listen('dFreeze',async()=>{
 const q=await desk.seal(choice,txt('dPurpose'),frozen?.id||null)
 if(frozen&&q.spec.purpose===frozen.spec.purpose&&q.spec.domain===frozen.spec.domain){editing=false;mode('dCurrent');return}
 activate(q)
})
listen('dRevise',()=>{
 if((result||measured)&&!confirm('Keep a copy first. A new request will require a fresh comparison. Open a revision?'))return
 editing=true;choose(frozen.spec.domain);value('dPurpose',frozen.spec.purpose);show('dCancel',true);mode('dCurrent');window.scrollTo(0,0)
})
listen('dCancel',()=>{editing=false;mode('dCurrent')})
async function readText(id,limit=220000){
 const f=get(id).files[0];demand(f&&f.size&&f.size<=limit,'Choose the original file within the size limit.')
 return new TextDecoder('utf-8',{fatal:true,ignoreBOM:true}).decode(await f.arrayBuffer())
}
for(const [b,f,inp] of [['dRestorePin','dPinFile','dPinInput'],['dRecallPin','dReceiptPinFile','dReceiptExpected']]){
 listen(b,()=>get(f).click())
 listen(f,async()=>{if(inp==='dReceiptExpected')markDirty();const pin=(await readText(f,128)).trim();demand(/^[a-f0-9]{64}$/.test(pin),'Choose a fingerprint file.');if(inp==='dReceiptExpected')markDirty();value(inp,pin);value(f,'')},'change')
}
listen('dRestore',async()=>{
 const q=await desk.reopen(await readText('dFile'),txt('dPinInput').trim().toLowerCase())
 if((frozen||choice||txt('dPurpose'))&&!confirm('Replace the request and any unsaved comparison in this tab?'))return
 activate(q)
})
listen('dSave',()=>writeFile('PAL-request-'+frozen.id.slice(0,10)+'.json',asJson(frozen.spec),'application/json'))
listen('dPin',()=>writeFile('PAL-request-'+frozen.id.slice(0,10)+'.txt',frozen.id+'\n'))
listen('dBrief',()=>{
 const s=frozen.spec
 const lines=['Claim Window · PAL Room 00',s.question,s.meaning,s.requiredAgreement,s.otherRequirements,
 'Respond to the attached frozen request, including the PAL-v2 inventory. Return a Lean 3.1.0 export of the named declarations and identify the request fingerprint in the handoff.',
 'Explain assumptions, evidence and anything left open. A statement match alone cannot establish a proof.',
 'Purpose supplied by requester',s.purpose||'(no additional text)','Request SHA-256',frozen.id,'Base request SHA-256',s.baseRequest,'Frozen request',asJson(s)]
 writeFile('PAL-brief-'+frozen.id.slice(0,10)+'.txt',lines.join('\n'))
})
const expressions={
 original:'f(x,y,z) = x/2',
 zero:'g(x,y,z) = x/2 + 0',
 circle:'g(x,y,z) = x/2 + 2(x² + y² + z²) − x(2x + 2y + z)',
 plane:'g(x,y,z) = x/2 + (2x + 2y + z − 9)'
}
function cells(target,max,need){
 const box=get(target);box.replaceChildren()
 for(const k of Object.keys(md)){
   const held=max&&md[k].rank<=md[max].rank
   const card=mk('div','','dCell'+(max?(held?' yes':' no'):'')+(k===need?' chosen':''))
   card.append(mk('strong',label(k)),mk('span',!max?'Unresolved':held?'Equal throughout':'Difference proved'))
   if(k===need)card.append(mk('small','Requested'))
   box.append(card)
 }
}
function downstream(){
 if(!result)return
 const t=desk.transfer(result,txt('dNext'))
 const first=!t.firstEstablished?'The current request still needs review. ':''
 say('dTransmit',first+(t.fromScopeAlone?'Every input for the later use is in the original domain. Agreement there would suffice.':'The original domain alone cannot justify that move. Part of the new domain lies outside it.'))
 say('dSpecific',t.forThisFormula===null?'No formula-specific rule applies.':(t.forThisFormula?'For this particular expression, a separate Lean rule covers the '+label(t.next).toLowerCase()+'.':'The particular formula fails at ('+t.witness.b.join(', ')+') in the new domain.')+' Other obligations and proof status still apply. The saved request stays unchanged.')
}
listen('dNext',downstream,'change')
const shortfalls={WithBound:'The bound admits 10 as well as 81/8.',WithAnswer:'The new premise assumes the result.'}
function present(info,key){
 clearResult();result=info
 const m=info.machine,t=info.transformation,known=t.domainOfAgreement
 each('[data-run]',b=>selected(b,b.dataset.run===key))
 say('dReplay',m.replayed?'Two recorded proof checks':'No matching proof replay')
 get('dReplay').className=m.replayed?'pill':'pill rust'
 say('dNames',m.names+'/55');say('dTypes',m.statements+'/55');say('dDefs',m.definitions+'/24')
 say('dClaim',(m.replayed?'Both checkers accepted the same submitted export. ':'Only the expression structure is compared here. ')+(m.strict?'The original inventory also matches.':'A changed item is listed below.')+' File '+small(info.delivery))
 say('dMax',known?'Agreement proved · '+label(known):'No recognized formula')
 get('dMax').className='pill'+(t.requestedAgreement?'':' rust')
 const titles={covered:'The requested scope is covered',counterexample:'A required input gives a different answer',unverified:'The formula fits. Proof replay is missing.',review:'The handoff still needs review'}
 say('dVerdict',titles[info.result]);get('dReport').dataset.verdict=info.result
 const explanation=t.rule==='circle'?'The quadratic correction vanishes on the whole circle, even on every line through zero and a circle point. A test elsewhere on the plane separates it.':
    t.rule==='plane'?'The correction vanishes exactly on the collision plane. The entire circle is inside it.':
    t.rule==='zero'?'Adding zero leaves every input unchanged.':'The position definition matches the original.'
 const issues=t.independentChanges.filter(i=>i.status!=='equivalent').map(i=>shortfalls[i.rule]||(i.status==='missing'?'A required theorem is missing.':i.name+' has an unsupported change.'))
 say('dReason',(known?explanation:'No position judgment is available because a formula, dependency or environment is unrecognized.')+' '+issues.join(' ')+(t.independentChanges.some(i=>i.status==='equivalent')?' Additional statements have certified rewrites.':''))
 say('dFormula',expressions[t.rule]||'');show('dFormula',!!known)
 const w=t.witness
 show('dWitness',!!w)
 if(w)say('dWitness','At ('+w.b.join(', ')+') the original returns '+w.asked+' and the replacement returns '+w.returned+'. This point belongs to the requested '+label(info.domain).toLowerCase()+'.')
 cells('dCases',known,info.domain)
 say('dProofText','The selected domain changes only lastX. Three saved statements use it. The Lean transport proofs show precisely why agreement on the circle is enough for these statements. The saved request can require more.')
 say('dEvidence',asJson(info))
 for(const [name,src] of Object.entries(DOMAIN.sources)){
   const item=mk('details');item.append(mk('summary',name),mk('pre',src));get('dSources').append(item)
 }
 const audit=mk('details');audit.append(mk('summary','Kernel replay and axiom reports'),mk('pre',asJson(DOMAIN.certs)))
 get('dSources').append(audit)
 value('dNext',info.domain==='circle'?'plane':'space')
 downstream();invalidateLater();show('dReport',true)
 if(get('dVerdict').getBoundingClientRect().bottom>innerHeight)get('dReport').scrollIntoView({block:'start'})
}
function replaceable(){
 return !result||(!txt('dNote')&&txt('dDecision')==='undecided')||confirm('Replace the current judgment and note? Save your comparison first if you need to keep it.')
}
each('[data-run]',b=>b.onclick=async()=>{
 if(working||!replaceable())return
 working=true;err('');clearResult()
 try{present(await desk.sample(frozen,b.dataset.run),b.dataset.run)}
 catch(e){err(e.message)}finally{working=false}
})
listen('dUpload',()=>get('dRaw').click())
listen('dRaw',async()=>{
 const f=get('dRaw').files[0];value('dRaw','')
 if(!f||!replaceable())return
 clearResult()
 demand(f.size>0&&f.size<=160*1024*1024,'Use a Lean export of up to 160 MiB.')
 say('dLoad','Reading on this device…')
 try{
  const report=await desk.readFile(frozen,new Uint8Array(await f.arrayBuffer()),async p=>{say('dLoad','Reading · '+Math.round(p*100)+'%');await new Promise(r=>setTimeout(r,1))})
  present(report,null)
 }finally{say('dLoad','')}
},'change')
async function comparison(pinOnly){
 const r=await desk.receipt(frozen,result,txt('dDecision'),txt('dNote'))
 const path='PAL-comparison-'+r.pin.slice(0,10)
 if(pinOnly)writeFile(path+'.txt',r.pin+'\n')
 else writeFile(path+'.json',asJson(r.body),'application/json')
}
listen('dReceipt',()=>comparison(false));listen('dReceiptPin',()=>comparison(true))
let reviewVersion=0
function markDirty(){
 reviewVersion++
 show('dVerified',false)
 say('dVerified','')
}
for(const name of ['dDecision','dNote','dReceiptExpected','dReceiptFile','dReceiptPinFile']){
   for(const event of ['input','change'])get(name).addEventListener(event,markDirty)
}
for(const [id,stamp] of [['dEarlierFile',false],['dEarlierStamp',true]]){
 listen(id,async()=>{
   const old=previousReceipt
   demand(old&&old.report===result,'Reopen the earlier comparison.')
   const file=await desk.receipt(frozen,result,old.record.review,old.record.notes)
   demand(file.pin===old.pin&&old===previousReceipt,'Earlier comparison differs. Recheck the file.')
   writeFile('Earlier-'+file.pin.slice(0,10)+(stamp?'.txt':'.json'),
       stamp?file.pin+'\n':asJson(file.body),stamp?'text/plain':'application/json')
 })
}
listen('dRecall',async()=>{
 markDirty()
 const at=reviewVersion, receiptID=txt('dReceiptExpected').trim().toLowerCase()
 const checked=await desk.verifyReceipt(frozen,await readText('dReceiptFile'),receiptID,result)
 demand(at===reviewVersion,'The comparison inputs changed during verification. Check again.')
 if(!replaceable())return
 present(checked.report,checked.key)
 previousReceipt={pin:receiptID,record:checked.human,report:checked.report}
 const oldChoice=Array.from(get('dDecision').options).find(o=>o.value===checked.human.review)
 say('dEarlierChoice',oldChoice.textContent)
 say('dEarlierNote',checked.human.notes)
 say('dEarlierPin','Earlier comparison · '+small(receiptID))
 show('dEarlier',true);get('dEarlier').open=true
 say('dVerified','Machine result reproduced. The earlier choice is shown separately. Your own decision starts open.')
 show('dVerified',true);get('dVerified').scrollIntoView({block:'nearest'})
})
function lab(){
 const a=Number(txt('dA'))/2,p=Number(txt('dP'))/2
 say('dAOut',a);say('dPOut',p)
 say('dProbe1','At (4, 0, 1) → '+(2-2*a)+'  ·  expected 2')
 say('dProbe2','At (0, 0, 0) → '+(-9*p)+'  ·  expected 0')
 say('dLabSummary',a?'A nonzero circle correction changes the plane.':p?'The change hides on the entire plane.':'Both corrections are gone.')
 cells('dLabCells',a?'circle':p?'plane':'space',null)
}
for(const id of ['dA','dP'])get(id).oninput=lab
for(const [id,a,p] of [['dOne',2,0],['dTwo',0,2],['dNone',0,0]])get(id).onclick=()=>{value('dA',a);value('dP',p);lab()}
