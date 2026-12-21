const C=candidateDesk(T,makePolynomialDesk(),CHART,{asJson,sha,demand})
 const cg=k=>document.getElementById('ca'+k),sayC=(k,s)=>cg(k).textContent=s
 let chosen=null,version=0
 function clearCandidate(drop=true){
   version++;chosen=null
   cg('Panel').hidden=true;cg('Checked').hidden=true;cg('Error').hidden=true
   if(drop){
     for(const k of ['Input','Stamp','File','FileID'])cg(k).value=''
     cg('Open').open=false
   }
 }
 function problem(e){
   cg('Error').hidden=false
   sayC('Error',e instanceof SyntaxError?'Could not read the candidate file.':e.message)
   cg('Error').scrollIntoView({block:'nearest'})
 }
 function circlePlot(d,allow){
   const group=cg('Dots');group.replaceChildren()
   const chart=(tag,attrs,label='')=>{
     const el=document.createElementNS('http://www.w3.org/2000/svg',tag)
     for(const [k,v] of Object.entries(attrs))el.setAttribute(k,v)
     el.textContent=label;group.append(el)
     return el
   }
   const decimal=s=>{const [a,b=1]=s.split('/');return Number(a)/Number(b)}
   const loc=p=>{const [x,_,z]=p.xyz.map(decimal);return [150-98*(27-8*x-2*z)/(3*Math.sqrt(10)),120-98*(2*z-1)/Math.sqrt(10)]}
   const within=(e,cap)=>{
     const [a,b='1']=e.replace('-','').split('/'),[x,y='1']=cap.split('/')
     return BigInt(a)*BigInt(y)<=BigInt(x)*BigInt(b)
   }
   let hit=0
   d.probes.forEach((row,i)=>{
      const [x,y]=loc(row),good=within(row.error,allow)
      if(good)hit++
      chart('circle',{cx:x,cy:y,r:7,stroke:'white','stroke-width':'2',fill:good?'#0b6b56':'#bd480b'})
      chart('text',{x:150+(x-150)*0.79,y:120+(y-120)*0.79+5,'text-anchor':'middle','font-size':'15'},String(i+1))
   })
   const w=d.region.witness
   if(w){
      const [x,y]=loc(w)
      chart('circle',{cx:x,cy:y,r:11,fill:'none',stroke:'#a4390e','stroke-width':'2'})
      chart('path',{d:'M'+(x-4)+' '+(y-4)+'l8 8m0 -8l-8 8',fill:'none',stroke:'#8d2509','stroke-width':'3'})
   }
   sayC('Count',hit+' of 5 probes within ±'+print(allow)+' m'+(w?' · × marks the miss':''))
   sayC('Diagram',cg('Count').textContent+'. Exact locations appear in the table below.')
 }
 function paint(c){
   const d=c.data,r=held.spec,reg=d.region,ring=['plane','band'].includes(r.model)
   const errors=d.rows.filter(t=>!t.inside).map(t=>t.index)
   const ok=d.admissible==='holds',open=d.admissible==='open'
   const at=d.target
   const mark=(k,t,yes)=>{sayC(k,t);cg(k).parentElement.classList.toggle('warn',!yes)}
   mark('At',d.atTarget?'Within your tolerance':'Outside your tolerance',d.atTarget)
   sayC('Values','Returned '+metric(at.got)+'. Reference '+metric(at.expected)+'. Signed error '+metric(at.error)+'.')
   mark('Match',ok?'Fits the stated evidence':open?'Still unresolved':'Does not fit',ok)
   sayC('Reason',!d.fitsRows?'A reading excludes this formula.':d.degreeCondition==='fails'?'The error has degree above two on the plane.':reg.status==='fails'?'A required input breaks the chosen assumption.':open?'The circle check needs more evidence.':'The formula is consistent with the measurements and assumptions as entered.')
   sayC('Rows',d.fitsRows?(d.rows.length?(d.rows.length===1?'The entered reading agrees.':'All '+d.rows.length+' readings agree.'):'No readings were supplied.'):'Incompatible with row'+(errors.length===1?' ':'s ')+errors.join(', ')+'.')
   sayC('Degree',d.degreeCondition==='unused'?'This request uses no degree assumption.':'Error degree after simplification is '+d.degree+' in space and '+d.planeDegree+' on the plane. The chosen model permits at most two on the plane.')
   cg('Plot').hidden=!ring
   if(ring)circlePlot(d,r.model==='plane'?'0':r.allowance)
   const w=reg.witness
   sayC('Scope',ring?(reg.status==='holds'?'The circle bound holds':w?'A miss on the circle':'The circle question is open'):r.model==='line'?'The two crossings':'Direct readings')
   sayC('Region',ring?(reg.reason==='zero circle remainder'?'The circle remainder is zero. Every point on the circle has zero error.':w?
     'The required error bound is ±'+print(r.model==='plane'?'0':r.allowance)+' m. A single point can rule it out.':
     reg.status==='open'?'The available calculation could not decide this bound.':'The complete circle is covered by four polynomial inequalities. Every piece has nonnegative coefficients after the recorded transformations.'):
     r.model==='line'?'The two signed errors are '+reg.values.map(x=>print(x.error)).join(' and ')+' m. The rest of the circle has no assumed bound.':'Only the listed observations constrain this formula.')
   cg('Witness').hidden=!w
   sayC('Witness',w?'At '+coords(w.xyz)+' the error is '+metric(w.error)+'.':'')
   sayC('Explanation',d.atTarget&&!ok?'The position is close enough at your chosen input. That does not establish the assumptions behind the interval.':
     !d.atTarget&&ok?'This formula is a possible miss under your assumptions. It shows why meeting the readings alone cannot guarantee the target.':
     ok?'This formula passes here. Other formulas may also fit the evidence. The range above describes all of them.':
     'This formula misses the requested position. Its fit to the evidence is a separate question.')
   sayC('Details','Error on the plane after substituting z = 9 − 2x − 2y is '+d.planeError+'. '+(ring?'The five probes suffice for exact equality of quadratic errors. Positive allowances require another argument.':''))
   const table=cg('Table');table.replaceChildren()
   const add=(key,o)=>{
      const tr=item('tr')
      for(const t of [key,coords(o.xyz),print(o.expected),print(o.got),print(o.error)])tr.append(item('td',t))
      table.append(tr)
   }
   add('Target',at);d.rows.forEach(m=>add('Row '+m.index,m))
   if(ring)d.probes.forEach((m,i)=>add('Probe '+(i+1),m))
   else if(reg.values)reg.values.forEach((m,i)=>add('Crossing '+(i+1),m))
   if(w)add('Miss',w)
   sayC('Work',reg.records?
     'Each circle point is on a ray from (2, 2, 1). For each sign of the slope, clear the denominator squared from the upper and lower error inequalities. L marks a region with nonnegative coefficients, I splits it in two, and ? means that region is still open. The raw calculation below includes the coefficients.':
     'The file records the actual expression, values, degree on the plane and any counterexample. The plot illustrates the calculation. The exact fractions decide it.')
   const inputs={model:r.model,target:r.target.xyz,delta:r.limit,eta:r.allowance??null,rows:res.observed.map(o=>[o.position,o.signed])}
   const match=CHART.examples.cases.find(v=>v.formula===d.formula&&asJson(v.facts)===asJson(inputs))
   cg('Proof').open=false;cg('ProofBody').hidden=!match
   if(match){
     demand(match.targetWithin===d.atTarget&&match.assumptions===d.admissible,'Calculation disagrees with the recorded proof. Review both.')
     const same=match.request===held.id&&match.calculation===d.calculation
     sayC('ProofTitle',same?'Recorded Lean proof for this frozen calculation':'Recorded Lean example with the same mathematical inputs')
     sayC('Coverage',(same?'The sample request and calculation fingerprints match.':'This proof comes from another request. It uses this exact formula text, model, velocity, tolerances and signed reading intervals.')+' The target theorem checks the answer. The evidence theorem checks the assumptions. The replay was recorded before this session. No earlier human choice is transferred.')
     sayC('ProofBody',match.code+'\n\nExample request '+match.request+'\nExample calculation '+match.calculation+'\nComplete Lean source '+CHART.examples.source+'\n'+asJson(CHART.examples.replay))
   }else{
     sayC('ProofTitle','Browser calculation · no matching example proof')
     sayC('Coverage','This set of inputs has no matching recorded example here. Save the tolerance request, comparison and formula check with their fingerprints. The kit can generate an individual Lean file and run both checkers for supported cases.')
     sayC('ProofBody','')
   }
   sayC('Exact',c.raw);sayC('Lean',CHART.code+'\n'+asJson(CHART.replay))
   chosen=c;cg('Panel').hidden=false
   cg('Panel').scrollIntoView({block:'start'})
 }
 async function inspectCandidate(replay=false){
    if(!res||processing)return
    processing=true;clearCandidate(false)
    const ticket=version,question=held,basis=res
    try{
      let c
      if(replay){
        const file=cg('File').files[0],pin=cg('Stamp').value.trim()
        demand(file&&file.size<=800000,'Choose the saved formula check and its fingerprint.')
        const raw=new TextDecoder('utf-8',{fatal:true,ignoreBOM:true}).decode(await file.arrayBuffer())
        c=await C.reopen(question,basis,raw,pin)
      }else c=await C.audit(question,basis,cg('Input').value)
      demand(ticket===version&&question===held&&basis===res,'The formula or readings changed. Recheck.')
      if(replay){
         cg('Input').value=c.data.formula
         sayC('Checked','Formula, readings and calculation reproduced under the retained request.')
         cg('Checked').hidden=false
      }
      paint(c)
    }catch(e){problem(e)}
    finally{processing=false}
 }
 cg('Input').oninput=()=>clearCandidate(false)
 cg('Check').onclick=()=>inspectCandidate()
 each('[data-candidate]',b=>b.onclick=()=>{
   if(processing)return
   cg('Input').value=C.samples[b.dataset.candidate]
   inspectCandidate()
 })
 for(const k of ['Stamp','File','FileID'])cg(k).oninput=()=>{version++;cg('Checked').hidden=true}
 cg('StampChoose').onclick=()=>cg('FileID').click()
 cg('FileID').onchange=async()=>{
    const f=cg('FileID').files[0],ticket=++version
    cg('Stamp').value='';cg('Error').hidden=true;cg('Checked').hidden=true
    try{
      demand(f&&f.size<100,'Choose a fingerprint file.')
      const t=(await f.text()).trim()
      demand(ticket===version&&/^[0-9a-f]{64}$/.test(t),'Changed or invalid fingerprint.')
      cg('Stamp').value=t
    }catch(e){problem(e)}
    finally{cg('FileID').value=''}
 }
 cg('Verify').onclick=()=>inspectCandidate(true)
 for(const [k,stamp] of [['Save',false],['Pin',true]])cg(k).onclick=()=>{
    if(chosen)tell('formula-check',chosen.pin,chosen.data,stamp)
 }
 put('Lean',TOLERANCE.code+'\n\n'+asJson(TOLERANCE.replay)+'\n\n'+TOLERANCE.extension.code+'\n\n'+asJson(TOLERANCE.extension.replay))
 tip();mode(false)
})()
