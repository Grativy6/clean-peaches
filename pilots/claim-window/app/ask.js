const request=PACKET.request,kept=PACKET.kept,cases=PACKET.cases
const palTitle='Did the promise survive?'
const overview={
  original:'q = 81/8',newProof:'q = 81/8',omitted:'No distance result',definition:'bₓ / 2 + 0',
  plane:'bₓ / 2 + (2bₓ + 2bᵧ + b_z − 9)',weaker:'q ≤ 11',scale:'8q = 81',decimal:'q = 10.125',
  premise:'True → A',reverseGuard:'(¬A) → A',echo:'A → A'
}
let labReport=null,anchor=null,personalReceipt=null,isPaste=false,busy=false
const jsonFile=(file,text)=>writeFile(file,text,'application/json')
const pinFile=(label,pin)=>writeFile(label+'-fingerprint.txt',pin+'\n')
const brief=(hash)=>hash.slice(0,9)+'…'+hash.slice(-5)
function clearError(){set('rqAlert','')}
function complain(err){
  set('rqAlert',err instanceof SyntaxError?'This file could not be read as JSON. Check the selected file or paste just the response object.':err.message||'Cannot perform this comparison.')
  $('rqAlert').scrollIntoView({block:'nearest'})
}
function listen(id,fn,kind='click'){
  $(id).addEventListener(kind,async()=>{
    if(busy)return
    clearError()
    busy=true
    const off=[...$('request').querySelectorAll('input:not(:disabled),textarea:not(:disabled),select:not(:disabled),button:not(:disabled)')]
    try{
      const pending=fn()
      if(pending&&typeof pending.then==='function'){
        off.forEach(b=>b.disabled=true)
        await pending
      }
    }catch(e){complain(e)}finally{off.forEach(b=>b.disabled=false);busy=false}
  })
}
function mode(page){
  for(const [btn,section] of [['rqDemo','rqLab'],['rqMine','rqPersonal'],['rqOpen','rqRestore']]){
    pressed($(btn),btn===page)
    $(section).hidden=btn!==page
  }
  const title=page==='rqDemo'?palTitle:page==='rqOpen'?'Reopen a saved request':anchor&&!editing?'Check the reply':'Keep the question first'
  set('rqTitle',title)
  set('rqSubtitle',page==='rqDemo'?'All eleven examples passed two proof checkers. See which changes preserve the request, and which let another answer through.':
    page==='rqOpen'?'Use a request file and the fingerprint you kept separately.':
    anchor&&!editing?'Compare the returned fields against your own copy. You still decide whether the evidence is enough.':
    'Decide what a complete answer needs before handing the work to anyone else.')
  clearError()
}
for(const id of ['rqDemo','rqMine','rqOpen'])listen(id,()=>mode(id))
function displayTargets(){
  if(!labReport)return
  const find=$('rqFilter').value.trim().toLowerCase()
  const list=$('rqList')
  list.replaceChildren()
  for(const r of labReport.comparison.rows){
    const t=request.targets.find(t=>t.name===r.name)
    if(![r.name,r.state,t.statement].join(' ').toLowerCase().includes(find))continue
    const d=node('details','rqListing'), s=node('summary')
    s.append(node('span','pill'+(r.state==='match'?'':' rust'),r.state),document.createTextNode(r.name))
    d.append(s,node('pre','',t.statement+'\n\nRequested  '+r.expected+'\nReceived   '+(r.received||r.state)))
    list.append(d)
  }
  if(!list.children.length)list.append(node('p','note','No matching entries.'))
  list.scrollTop=0
}
function renderLab(observed){
  $('rqReading').hidden=true
  const hit=Object.keys(cases).find(k=>cases[k].observed.raw===observed.raw)
  const run=cases[hit]
  if(run)demand(JSON.stringify(run.observed)===JSON.stringify(observed),'The saved inventory differs from the fresh reading.')
  const diff=compareLean(request,observed)
  const meaning=compareScope(request,observed,diff,LIBRARY)
  labReport={format:'claim-window.lean-comparison/2',request:kept,delivery:observed.raw,meaning,
    recordedReplays:run?{leanchecker:run.leanchecker,lean4lean:run.lean4lean}:null,
    reportedLean:observed.lean,declaredAxioms:observed.axioms,comparison:diff}
  for(const b of document.querySelectorAll('[data-example]'))pressed(b,b.dataset.example===hit)
  const t=diff.rows.filter(r=>r.kind==='thm'),d=diff.rows.filter(r=>r.kind==='def')
  const good=rows=>rows.filter(r=>r.state==='match').length+'/'+rows.length
  set('rqShort',brief(kept));set('rqProof',run?'Both checkers passed':'Proof replay unknown')
  $('rqProof').className='pill'+(run?'':' rust')
  const info=overview[hit]
  set('rqMath',info||(diff.matches?'All entries match':meaning.entries.length===1&&meaning.entries[0].returned||'Review the file'))
  set('rqCount',t.filter(r=>!['missing','wrong kind'].includes(r.state)).length+'/'+t.length)
  set('rqExact',good(t));set('rqDefs',good(d))
  const [headline,why]=verdict(meaning)
  set('rqVerdict',headline)
  set('rqWhy',why)
  $('rqDecision').classList.toggle('warn',!meaning.covered)
  $('rqDecision').dataset.outcome=meaning.outcome
  showMeaning(meaning,!!run)
  const issues=$('rqProblems')
  issues.replaceChildren()
  for(const r of diff.rows.filter(r=>r.state!=='match')){
    const block=node('div','human')
    const before=request.targets.find(t=>t.name===r.name).statement
    block.append(node('strong','literal',r.name+' · '+r.state),node('code','literal','Asked for  '+before.replace(/:\s*\n\s*/g,' : ')))
    const evidence=meaning.entries.find(u=>u.name===r.name)
    const text=evidence?.returned||(r.state==='missing'?'Missing':'No checked rewrite for this expression')
    block.append(node('code','literal','Returned   '+text))
    issues.append(block)
  }
  if(!diff.leanMatches)issues.append(node('p','human','The reported Lean revision changed.'))
  for(const a of diff.extra)issues.append(node('p','human','Additional axiom · '+a))
  set('rqChanges',!issues.children.length?'All requested entries accounted for':'What changed?')
  set('rqIds','Request SHA-256\n'+kept+'\n\nDelivery SHA-256\n'+observed.raw+
    '\n\n'+(run?'Recorded leanchecker · '+run.leanchecker+'\nRecorded lean4lean · '+run.lean4lean:'No recorded proof replay for these bytes.'))
  set('rqOrigin','Compare the statement or definition recorded before the trial with its returned fingerprint below. The names are searchable. The two replays share one export.')
  $('rqFilter').value=''
  $('rqAudit').hidden=false
  $('rqReturn').hidden=false
  displayTargets()
}
listen('rqFilter',displayTargets,'input')
for(const b of document.querySelectorAll('[data-example]'))b.onclick=()=>{
  if(busy)return
  clearError()
  $('rqReading').hidden=true
  renderLab(cases[b.dataset.example].observed)
}
listen('rqReceipt',()=>jsonFile('PAL-comparison.json',asJson(labReport)))
listen('rqPalSave',()=>jsonFile('PAL-v2.request.json',asJson(request)))
listen('rqPalId',()=>pinFile('PAL-v2',kept))
listen('rqRaw',()=>$('rqRawFile').click())
listen('rqRawFile',async()=>{
  const file=$('rqRawFile').files[0]
  if(!file)return
  $('rqRawFile').value=''
  labReport=null
  $('mwSection').hidden=true
  $('mwCards').replaceChildren()
  $('rqReturn').hidden=true
  $('rqAudit').hidden=true
  for(const b of document.querySelectorAll('[data-example]'))pressed(b,false)
  const show=t=>{set('rqReading',t);$('rqReading').hidden=false}
  show('Reading this export on your device…')
  try{
    demand(file.size<=limit,'Select an export no larger than 160 MiB.')
    const observed=await inspectLean(new Uint8Array(await file.arrayBuffer()),request.targets,false,
      async fraction=>{show('Reading export · '+Math.round(fraction*100)+'%');await new Promise(resolve=>setTimeout(resolve,1))})
    renderLab(observed)
    $('rqReading').hidden=true
  }catch(err){show('No comparison. Select another file or an example.');throw err}
},'change')
let editing=false
function field(label,type,placeholder,value,max){
  const group=node('label','',label)
  const input=node(type)
  if(type==='select'){
    input.append(new Option('Choose…',''))
    for(const k of relations)input.append(new Option(k,k))
  }else{
    input.maxLength=max
    input.placeholder=placeholder
    if(type==='textarea')input.rows=1
  }
  input.value=value||''
  group.append(input)
  return group
}
function addCriterion(data={},returned=false){
  const wrap=$(returned?'rqManualBody':'rqCriteria')
  demand(wrap.children.length<24,'Use up to 24 results per request.')
  const box=node('fieldset','rqFields')
  box.append(node('legend','',returned?'Returned result':'Requested result'),
    field('Label','input','Squared distance',data.subject,150),
    field('Relation','select','',returned?'':data.relation||'='),
    field('Value or phrase','textarea','Exact value',returned?'':data.value,600),
    field('Unit, if any','input','Optional',returned?'':data.unit,60))
  if(!returned){
    const relation=box.querySelector('select'),value=box.querySelector('textarea')
    relation.add(new Option('Find exact',findNumber),1)
    relation.value=data.relation||findNumber
    const update=()=>{
      value.readOnly=relation.value===findNumber
      value.placeholder=value.readOnly?'Unknown until answered':'Exact value or phrase'
      value.closest('label').hidden=value.readOnly
      box.classList.toggle('rqUnknown',value.readOnly)
    }
    relation.onchange=update;update()
  }
  if(returned){
    box.querySelector('input').readOnly=true
    const empty=node('button','link','Clear')
    empty.onclick=()=>{for(const e of box.querySelectorAll('textarea,select,input:not([readonly])'))e.value='';invalidate()}
    box.append(empty)
  }else{
    const del=node('button','link','Remove')
    del.onclick=()=>{
      if(wrap.children.length===1){complain(Error('Keep at least one result.'));return}
      box.remove();clearError()
    }
    box.append(del)
  }
  wrap.append(box)
}
function readRows(id){
  return [...$(id).children].map(row=>{
    const [subject,relation,value,unit]=[...row.querySelectorAll('input,select,textarea')].map(el=>el.value)
    return {subject,relation,value:relation===findNumber?'':value,unit}
  })
}
function invalidate(){
  personalReceipt=null
  $('rqMyResult').replaceChildren()
  $('rqMyResult').hidden=$('rqWrite').hidden=true
  clearError()
}
function switchReply(paste){
  invalidate();isPaste=paste
  pressed($('rqPaste'),paste);pressed($('rqManual'),!paste)
  $('rqPasteBody').hidden=!paste;$('rqManualBody').hidden=paste
}
function hasDraft(){
  return $('rqQuestion').value||readRows('rqCriteria').some(t=>t.subject||t.unit||t.value||t.relation!==findNumber)
}
function draft(task){
  editing=true
  $('rqQuestion').value=task?.question||''
  $('rqCriteria').replaceChildren()
  for(const item of task?.criteria||[{}])addCriterion(item)
  $('rqDraft').hidden=false;$('rqLocked').hidden=true
  $('rqCancel').hidden=!anchor
  mode('rqMine')
}
function showLocked(){
  editing=false
  $('rqDraft').hidden=true;$('rqLocked').hidden=false
  mode('rqMine')
}
function hold(task,pin,text){
  anchor={task,pin,text}
  set('rqAsked',task.question)
  $('rqKept').replaceChildren();$('rqManualBody').replaceChildren()
  for(const t of task.criteria){
    $('rqKept').append(node('div','rqListing',showRow(t)))
    addCriterion(t,true)
  }
  $('rqText').value=askText(task,pin)
  $('rqPin').value=pin
  $('rqReply').value=''
  switchReply(false);showLocked()
}
listen('rqAdd',()=>addCriterion())
listen('rqFill',()=>{
  if(hasDraft()&&!confirm('Replace the draft with the distance example?'))return
  draft({question:'What is the exact squared velocity distance between the two PAL choices at depth +1?',criteria:[{subject:'Squared distance',relation:'=',value:'81/8',unit:'m²/s²'}]})
})
function bringQuestion(){
  if(anchor&&!editing){mode('rqMine');statusMsg('Your previous copy is frozen. Start a revision before using another case.');return}
  if($('rqQuestion').value&&!confirm('Replace only the draft question with the current case question?'))return
  $('rqQuestion').value=doc.question
  mode('rqMine')
}
listen('rqFrom',bringQuestion)
listen('rqStartCase',()=>{tab('request');bringQuestion()})
listen('rqSeal',async()=>{
  const task={format:askFormat,question:$('rqQuestion').value,criteria:readRows('rqCriteria')}
  checkRequest(task)
  if(anchor&&!confirm('Freeze this revision as a new request? Keep your earlier file and fingerprint separately. The in-tab comparison will be replaced.'))return
  const text=asJson(task)
  hold(task,await sha(bytesOf(text)),text)
})
listen('rqFork',()=>draft(anchor.task))
listen('rqCancel',showLocked)
listen('rqSave',()=>jsonFile('request-'+anchor.pin.slice(0,10)+'.json',anchor.text))
listen('rqIdSave',()=>pinFile('request-'+anchor.pin.slice(0,10),anchor.pin))
listen('rqBrief',()=>writeFile('brief-'+anchor.pin.slice(0,10)+'.txt',askText(anchor.task,anchor.pin)))
listen('rqManual',()=>switchReply(false))
listen('rqPaste',()=>switchReply(true))
listen('rqManualBody',invalidate,'input')
listen('rqManualBody',invalidate,'change')
listen('rqReply',invalidate,'input')
listen('rqFileBtn',()=>$('rqFile').click())
listen('rqFile',async()=>{
  const file=$('rqFile').files[0]
  if(!file)return
  invalidate();$('rqFile').value='';$('rqReply').value=''
  demand(file.size<=200000,'Use a reply smaller than 200 KB.')
  $('rqReply').value=new TextDecoder('utf-8',{fatal:true}).decode(await file.arrayBuffer())
},'change')
listen('rqCompare',()=>{
  invalidate()
  demand(anchor&&!editing,'Freeze the request first.')
  const response=isPaste?strictJSON($('rqReply').value):{format:replyFormat,request:anchor.pin,
    answers:readRows('rqManualBody').filter(r=>r.relation||r.value||r.unit)}
  const result=compareReply(anchor.task,anchor.pin,response)
  const numbers=personalReading(result)
  const receipt={format:'claim-window.comparison/2',numbers,request:anchor.pin,mode:isPaste?'structured reply':'manual entry',
    question:anchor.task.question,reply:response,comparison:result,scope:'Literal fields and exact numeric equality where supported. Check the evidence yourself.'}
  const out=$('rqMyResult')
  const flag=node('div','answer'+(result.matches?'':' warn'))
  flag.append(node('strong','',result.matches?(anchor.task.criteria.some(t=>t.relation===findNumber)?'Requested form supplied. Check the number.':'All requested fields match'):'Review the differences'),
    node('p','note',isPaste?'The reply supplied these fields. Verify them against the actual work.':'These are the fields you entered. Verify them against the actual work.'))
  out.append(flag)
  if(!result.matches&&numbers.same){
    flag.classList.remove('warn')
    flag.querySelector('strong').textContent='Same numeric value · wording changed'
  }
  for(const [i,r] of result.results.entries()){
    const box=node('div','rqListing')
    box.append(node('strong','',numbers.arithmetic[i]?.same?'Review · value spelling only':r.changes.length?'Review · '+r.changes.join(', '):r.expected.relation===findNumber?'Form matches · value needs evidence':'Fields match'),
      node('p','literal','Asked for   '+showRow(r.expected)),node('p','literal','Returned   '+(r.received?showRow(r.received):'No answer')))
    const arithmetic=numbers.arithmetic[i]
    if(arithmetic)box.append(node('p',arithmetic.same?'literal mwExact':'literal',arithmetic.same?
      'Same rational value. Exact cross-products give '+arithmetic.left+' = '+arithmetic.right+'.':
      'Different numbers. Exact cross-products give '+arithmetic.left+' ≠ '+arithmetic.right+'.'))
    out.append(box)
  }
  for(const r of result.extras)out.append(node('p','human literal','Unrequested result · '+showRow(r)))
  personalReceipt=receipt
  out.hidden=$('rqWrite').hidden=false
  out.scrollIntoView({block:'nearest'})
})
listen('rqWrite',()=>{if(personalReceipt)jsonFile('comparison-'+anchor.pin.slice(0,10)+'.json',asJson(personalReceipt))})
listen('rqReopen',async()=>{
  const pin=$('rqExpected').value.trim().toLowerCase(),file=$('rqSource').files[0]
  demand(file&&file.size<=200000,'Choose a saved request under 200 KB.')
  demand(/^[0-9a-f]{64}$/.test(pin),'Paste the 64 characters you kept before the work.')
  const bytes=new Uint8Array(await file.arrayBuffer())
  demand(await sha(bytes)===pin,'Fingerprint mismatch. The file was not opened. Your current request is unchanged.')
  if(pin===kept){mode('rqDemo');renderLab(cases.weaker.observed)}
  else{
    const text=new TextDecoder('utf-8',{fatal:true,ignoreBOM:true}).decode(bytes)
    const task=strictJSON(text)
    checkRequest(task)
    demand(text===asJson(task),'Use the original saved request file.')
    if((anchor||hasDraft())&&!confirm('Replace this tab’s personal request and comparison with your saved request?'))return
    hold(task,pin,text)
  }
  $('rqSource').value='';$('rqExpected').value=''
})
addCriterion()
tab(location.hash==='#tolerance'?'tolerance':location.hash==='#saveCheck'?'lesson':location.hash==='#request'?'request':'domains')
if(location.hash==='#saveCheck')$('saveCheck').scrollIntoView()
renderLab(cases.definition.observed)
hashOf(request).then(h=>demand(h===kept,'The packaged request does not match its fingerprint.')).catch(e=>{
  $('rqLab').replaceChildren(node('p','error',e.message))
})
