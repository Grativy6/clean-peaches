listen('fBack',()=>{mode('dCurrent');window.scrollTo(0,0)})
for(const [key,[label0,input]] of Object.entries(fj.presets)){
 const b=mk('button',label0);b.dataset.expression=key
 b.onclick=()=>{if(!working){value('fInput',input);invalidateJob();err('');get('fCheck').click()}}
 get('fPicks').append(b)
}
for(const id of ['fInput','fTaskFile','fTaskPin','fPinFile'])get(id).addEventListener('input',()=>invalidateJob())
function formulaResult(job){
 latestJob=job
 const t=job.job.detail,s=t.coverage[t.domain],equal=s.status==='equal',name=label(t.domain).toLowerCase()
 const where=t.domain==='space'?'throughout the whole space':'everywhere on the '+name
 const method=t.shape==='higher'?'The exact polynomial identity is decisive. These sample points are included to show the limits of a shorter test.':
    t.shape==='affine'?'The expanded error is at most linear. Three specified circle points determine the plane. One point off it settles the remaining direction.':
    'The error has degree at most two. Five specified circle points settle the ring. The point (4, 0, 1) settles the remaining freedom in the plane. In space, check the origin and each of the three unit axes. Four arbitrary points outside the plane can miss a change.'
 say('fOutcome',equal?'Same position '+where:'Different at a required input')
 say('fReplay',job.receipt?'Recorded Lean replay for this expression':'Exact calculation · Lean draft only')
 get('fReplay').className=job.receipt?'pill':'pill rust'
 say('fWhy',equal?'The difference vanishes on the entire requested set. Check whether your intended use includes anything beyond it.':'The witness below is inside the frozen domain. A single disagreement is enough to reject a claim of equality there.')
 show('fWitness',!!s.witness)
 if(s.witness){
  const w=s.witness
  say('fWitness','At ('+w.xyz.join(', ')+'), the original gives '+w.expected+', the return gives '+w.got+' and the difference is '+w.difference+'.')
 }
 const box=get('fCells')
 box.replaceChildren()
 for(const k of ['circle','plane','space']){
   const agree=t.coverage[k].status==='equal',b=mk('div','','dCell '+(agree?'yes':'no')+(t.domain===k?' chosen':''))
   b.append(mk('strong',label(k)),mk('span',agree?'Agrees':'Differs at ('+t.coverage[k].witness.xyz.join(', ')+')'))
   if(t.domain===k)b.append(mk('small','Requested'))
   box.append(b)
 }
 let binding='Separate formula check. Inspect an actual PAL return in the frozen request to compare its expression with this one.'
 let match=false
 if(result){
    const link=fj.link(job,result)
    binding='Return '+small(result.delivery)+' · '+link.why
    match=link.status==='same'
 }
 say('fBind',binding);get('fBind').className='answer'+(match?'':' warn')
 say('fDegree','Error degree '+(t.error==='0'?'· zero polynomial':t.degree))
 const n=t.sample.filter(w=>w.difference==='0').length
 say('fCounts',n+' of '+t.sample.length+' sample readings agree')
 const extra=job.receipt?.id
 show('fMarks',extra==='seventh'||extra==='ninth')
 if(extra==='seventh'||extra==='ninth'){
    const i=extra==='seventh'
    say('fDistinct',i?'At mark seven · (13/4, 1/4, 2)':'At mark nine · (9/4, 9/4, 0)')
    say('fBreak',i?'The first six distinct circle readings agree. The seventh changes 13/8 to 79/32.':'The first eight distinct circle readings agree. The ninth changes 9/8 to −99/2. The computation can also find a different witness.')
    say('fExplanation','Room A proved that 2d + 1 distinct circle points suffice given a proof of degree at most d. These examples reach the last point. The new Lean check links the stated degree and witness to exactly this expression. They also pass all ten probes used for a quadratic.')
 }
 say('fMethod',method+(n===t.sample.length&&!equal?' Here every sample agrees, yet the expression fails. The lower-degree premise is missing.':''))
 const body=get('fRows');body.replaceChildren()
 for(const p of t.sample){
   const row=mk('tr')
   for(const cell of ['('+p.xyz.join(', ')+')',p.expected,p.got,p.difference])row.append(mk('td',cell))
   if(p.difference!=='0')row.className='notSame'
   body.append(row)
 }
 say('fExact','Expanded return\n'+t.normalized+'\n\nError from x/2\n'+t.error+'\n\nError = A·P + B·Q + remainder\nA = '+t.planeFactor+'\nB = '+t.circleFactor+'\nRemainder = '+t.remainder)
 say('fDetails',asJson({request:job.job.request,pin:job.pin,source:job.job.proofSource,replay:job.receipt||'No matching proof in this release. Use the local kit.'}))
 say('fLean',job.lean);show('fResults',true)
 if(get('fOutcome').getBoundingClientRect().bottom>innerHeight)get('fResults').scrollIntoView({block:'start'})
}
listen('fCheck',async()=>{
 invalidateJob()
 const rev=formulaVersion
 const j=await fj.build(frozen,txt('fInput'))
 demand(rev===formulaVersion,'Expression changed during comparison. Run it again.')
 formulaResult(j)
})
listen('fLoadPin',()=>get('fPinFile').click())
listen('fPinFile',async()=>{
 invalidateJob();const s=(await readText('fPinFile',128)).trim()
 demand(/^[0-9a-f]{64}$/.test(s),'Use the formula fingerprint.')
 value('fTaskPin',s);value('fPinFile','')
},'change')
listen('fRecheck',async()=>{
 invalidateJob();const rev=formulaVersion
 const job=await fj.readJob(frozen,await readText('fTaskFile',160000),txt('fTaskPin').trim())
 demand(rev===formulaVersion,'Inputs changed. Recheck the task.')
 value('fInput',job.job.detail.input);formulaResult(job)
})
for(const [btn,ext,part,type] of [['fSave','json','text','application/json'],['fSavePin','txt','pin','text/plain'],['fSaveLean','lean','lean','text/plain']]){
 listen(btn,()=>{
  demand(latestJob&&latestJob.job.detail.input===txt('fInput')&&latestJob.job.request===frozen.id,'Recheck this formula.')
  writeFile('PAL-formula-'+latestJob.pin.slice(0,10)+'.'+ext,latestJob[part]+(part==='pin'?'\n':''),type)
 })
}
for(const id of ['dNext','laterPurpose']){
 for(const event of ['input','change'])get(id).addEventListener(event,invalidateLater)
}
listen('laterFreeze',async()=>{
 invalidateLater()
 const v=laterVersion,source=result
 const q=await desk.seal(txt('dNext'),txt('laterPurpose'),frozen.id)
 const key=Object.keys({...PACKET.cases,circle:DOMAIN.circle}).find(k=>(k==='circle'?DOMAIN.circle:PACKET.cases[k]).observed.raw===source.delivery)
 let c=null
 if(key){
   const next=await desk.sample(q,key)
   demand(next.delivery===source.delivery,'Different delivery.')
   c=await desk.receipt(q,next)
   await desk.verifyReceipt(q,asJson(c.body),c.pin)
 }
 demand(v===laterVersion&&source===result,'The later use changed. Freeze it again.')
 later={q,c}
 say('laterTitle',label(q.spec.domain)+' · new request '+small(q.id))
 say('laterResult',c?'Same delivery '+small(source.delivery)+' · '+({covered:'Scope covered',counterexample:'Required input fails',review:'Needs review',unverified:'Replay missing'})[c.body.checked.result]+'. New judgment left open.':'The new request is frozen. Reopen it and inspect the unlisted export again. No conclusion was copied.')
 show('laterFiles',!!c);show('laterSaved',true)
})
for(const [btn,isReport,pinOnly] of [['laterSave',false,false],['laterPin',false,true],['laterReport',true,false],['laterReportPin',true,true]]){
 listen(btn,()=>{
  demand(later&&later.q.spec.previous===frozen.id&&later.q.spec.domain===txt('dNext')&&later.q.spec.purpose===txt('laterPurpose'),'Freeze the later use again.')
  const pin=isReport?later.c.pin:later.q.id
  writeFile('Later-'+(isReport?'comparison-':'request-')+pin.slice(0,10)+(pinOnly?'.txt':'.json'),pinOnly?pin+'\n':asJson(isReport?later.c.body:later.q.spec),pinOnly?'text/plain':'application/json')
 })
}
