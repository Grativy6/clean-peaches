// The slider samples examples. The universal statements come from the checked rules.
const explanations={
  AddedZero:['Same function on every input','Adding zero to bₓ / 2 changes the written definition. Lean proved the functions equal on every velocity vector, so later appearances of lastX retain their meaning.'],
  OnPlane:['Only agrees on the collision plane','All 55 theorem statements match. The returned definition adds 2bₓ + 2bᵧ + b_z − 9. Every collision on the circle makes that term zero. The original function also had a value away from the plane.'],
  WithTrue:['Same promise · True costs nothing','A proof with the premise True can be used immediately. Supply the proof of True. In the other direction, an unconditional proof works with that extra premise.'],
  WithDenial:['Same promise · proof by contradiction','If the equality failed, its denial would hold. The new implication would then give the equality, a contradiction. The converse uses the equality directly. This rule uses classical logic.'],
  WithScale:['Same promise · both directions','Multiplying by eight gives 8q = 81. Dividing by eight recovers q = 81/8. Lean checked both directions for every real candidate q.'],
  WithDecimal:['Same exact value','In this real-number expression, 10.125 is exactly 81/8. No rounding or tolerance is involved. Lean checked both directions for all real values.'],
  WithBound:['A bound replaced the equality','The exact value satisfies the bound. The bound alone also admits 10. It cannot recover an exact value. This is a counterexample about the reporting rule, not a second solution of the collision.'],
  WithAnswer:['The premise assumes the answer','If the equality holds, the implication holds. If it fails, the premise is false and the implication still holds. The reply rules out no candidate value.']
}
function verdict(s){
 if(!s.versionAndAxioms)return ['Review the environment','The reported Lean revision or the allowed axiom names changed. No rewrite is cleared.']
 if(s.outcome==='literal')return ['Matches the saved request','All 55 theorem statements and all 24 local definitions match. Different proof steps may still have been used.']
 if(s.entries.length===1&&s.entries[0].status==='missing')return ['A promised statement is missing','A rule about equivalent wording cannot supply an absent result.']
 if(s.entries.length===1&&s.entries[0].rule&&explanations[s.entries[0].rule])return explanations[s.entries[0].rule]
 if(s.outcome==='equivalent')return ['Each edit preserves the promise','Every changed row has a rule checked for this particular statement or definition. The other required rows still match.']
 return ['Review the differences','At least one change is outside the checked rules. A person can inspect it below. No conclusion about equivalence is inferred from a missing rule.']
}
const signedNumber=v=>String(v).replace('-','−')
function sample(box,entry){
 const plane=['AddedZero','OnPlane'].includes(entry.rule)
 const label=node('label','mwPrompt',plane?'Test an input to lastX':'Try a reported squared distance')
 const slider=node('input')
 slider.type='range';slider.step='1';slider.min=plane?'0':'64';slider.max=plane?'8':'96'
 slider.value=plane?'8':'80'
 const line=node('div','row'),num=node('output','mwNum')
 label.append(slider)
 const choices=node('div','tools')
 const key=node('div','mwReadings'),status=node('p','note')
 const desc=node('p','note',plane?'Move along b = t(2, 2, 1) from the zero vector to the frictionless answer. Only the right endpoint is on the collision plane.':'q stands for a proposed answer. The slider runs from 8 to 12 in eighths. The proof covers every real q.')
 line.append(num,choices)
 const badge=(title,answer,good)=>{
    const b=node('div',good?'mwOk':'mwMiss')
    b.append(node('span','',title),node('strong','',answer))
    key.append(b)
 }
 function draw(){
    const x=+slider.value,q=x/8;key.replaceChildren()
    if(plane){
      num.textContent='b = ('+[2*q,2*q,q].join(', ')+')'
      const y=entry.rule==='OnPlane'?q+9*(q-1):q
      badge('Original value',signedNumber(q),true)
      badge('Returned value',signedNumber(y),y===q)
      status.textContent=y===q?(entry.rule==='OnPlane'?'They meet here. Try the zero vector to test the whole function.':'The two values agree for every point on this line and beyond it.'):'Different by '+signedNumber(Math.abs(q-y))+'. Both formulas have a value here, even though this input is outside the collision circle.'
    }else{
      const wanted=x===81
      const got=entry.rule==='WithBound'?x<=88:entry.rule==='WithAnswer'?true:wanted
      num.textContent='q = '+q+(x===81?'  (81/8)':'')
      badge('Saved equality',wanted?'Allows':'Rejects',wanted)
      badge('Returned statement',got?'Allows':'Rejects',got===wanted)
      status.textContent=got!==wanted?'The reply admits this number. The original equality excludes it.':(entry.status==='equivalent'?'The same answer passes both tests. The Lean proof establishes this across every input.':'They agree at this value. A single agreement cannot establish equivalence. Try 10.')
      if(!got&&!wanted)status.textContent=entry.status==='equivalent'?'Both tests exclude this value. Lean checked that the tests agree for every input.':'Both tests exclude this value. Try 10 to see the gap.'
    }
    slider.setAttribute('aria-valuetext',num.textContent)
    for(const b of choices.children)pressed(b,b.dataset.value===slider.value)
 }
 for(const [label,n] of (plane?[['Zero vector',0],['Halfway',4],['Blue out',8]]:[['10',80],['81/8',81],['11',88],['12',96]])){
   const b=node('button','',label);b.dataset.value=String(n);b.onclick=()=>{slider.value=String(n);draw()};choices.append(b)
 }
 slider.oninput=draw
 box.append(line,label,key,status,desc)
 draw()
}
function showMeaning(info,recorded){
 const wrap=$('mwCards')
 wrap.replaceChildren()
 const elements=info.entries.filter(r=>r.rule)
 $('mwSection').hidden=!elements.length
 if(!elements.length)return
 for(const item of elements){
   const card=node('article','mwEntry')
   const head=node('div','row')
   const okay=item.status==='equivalent'
   head.append(node('h3','',item.returned),node('span','pill'+(okay?'':' rust'),okay?'Both directions checked':item.status==='restricted'?'Restricted domain':'Missing direction'))
   card.append(head)
   if(info.entries.length>1)card.append(node('p','note',explanations[item.rule][1]))
   sample(card,item)
   const details=node('details'),summary=node('summary','','Inspect the Lean evidence')
   const names=item.theorems.map(n=>n.split('.').at(-1))
   const lines=LIBRARY.code.trim().split('\n')
   const blocks=LIBRARY.code.split(/\n\s*\n/).filter(para=>names.some(n=>para.includes('theorem '+n+' ')))
   details.append(summary,node('p','note','The package records acceptance of the rule export by leanchecker and lean4lean. They checked the same proof terms. '+(recorded?'Replay records also exist for the submission.':'The submitted proof has no replay record here.')))
   details.append(node('pre','literal',blocks.join('\n\n')))
   details.append(node('p','note','Expected and returned expression fingerprints are compared independently of the file name.'))
   details.append(node('pre','literal',item.name+'\nRequested  '+item.expected+'\nReturned   '+item.received+'\nRule export '+info.ruleExport+'\nSource file '+info.source))
   const all=node('details');all.append(node('summary','','All 26 statements, proofs and axiom reports'),node('pre','literal',lines.join('\n')+'\n\n'+LIBRARY.audit.join('\n')))
   details.append(all)
   card.append(details);wrap.append(card)
 }
}
function personalReading(result){
 const arithmetic=result.results.map(r=>explainNumber(r))
 const same=!result.results.some(r=>r.expected.relation==='=')?null:result.results.every((r,i)=>!r.changes.length||arithmetic[i]?.same===true)&&result.extras.length===0
 return {arithmetic,same,source:'Literal comparison plus exact integer arithmetic for equality fields. No proof replay or interpretation of prose.'}
}
