;(()=>{
 const T=makeToleranceDesk(TOLERANCE,{asJson,sha,demand})
 const get=id=>document.getElementById('tl'+id)
 const editRaw=new WeakMap()
 const put=(k,v)=>get(k).textContent=v
 const show=(k,on)=>get(k).hidden=!on
 const val=(k,v)=>{
    const z=get(k)
    if(v===undefined){const r=editRaw.get(z);return r&&z.value===r.text?r.raw:z.value}
    z.value=v
    if(z.tagName==='TEXTAREA')editRaw.set(z,{raw:v,text:z.value})
 }
 const item=(tag,s='',cls='')=>{let n=document.createElement(tag);n.className=cls;n.textContent=s;return n}
 const each=(s,fn)=>document.querySelectorAll(s).forEach(fn)
 const print=s=>T.decimal(s),coords=a=>'('+a.map(print).join(', ')+')'
 const metric=s=>{
   const [x,y='1']=s.split('/'),cm=100*Number(x)/Number(y)
   return print(s)+' m'+(print(s).includes('/')&&Math.abs(cm)>=0.0005&&Math.abs(cm)<1000?' (about '+(+cm.toFixed(3))+' cm)':'')
 }
 const exact=a=>'['+a.map(print).join(', ')+']'
 let held=null,res=null,selected='',processing=false,rev=0,changing=false
 function clearVerified(){rev++;show('Confirmed',false);put('Confirmed','')}
 function error(e){show('Error',!!e);put('Error',e||'');if(e)get('Error').scrollIntoView({block:'nearest'})}
 function prior(text,human){
    put('PriorReason',text)
    put('Prior',get('Decision').querySelector('[value="'+human.decision+'"]').textContent+'\n'+human.note)
    show('Previous',true);get('Previous').open=true
 }
 function reset(){
    clearCandidate()
    if(res&&(val('Note')||val('Decision')!=='open'))prior('Your previous decision was set aside because the comparison changed. No decision moves to the next comparison.',{decision:val('Decision'),note:val('Note')})
    res=null;clearVerified();show('Report',false);valueClean()
 }
 function valueClean(){val('Decision','open');val('Note','')}
 function guarded(id,op,event='click'){
    get(id).addEventListener(event,async()=>{
       if(processing)return
       processing=true;error('')
       try{await op()}catch(e){error(e instanceof SyntaxError?'Unreadable comparison. Check the selected file.':e.message)}
       finally{processing=false}
    })
 }
 function mode(open){
    error('')
    for(const name of ['Ask','Locked','Open'])show(name,name===(open?'Open':held&&!changing?'Locked':'Ask'))
    get('Load').setAttribute('aria-pressed',String(open));get('Return').setAttribute('aria-pressed',String(!open))
    window.scrollTo(0,0)
 }
 function tip(){
   try{
    const p=T.point(val('X'),val('Y'))
    put('Point','You need '+coords(p.xyz)+' · The requested position is '+print(p.reference)+' m.')
   }catch{put('Point','Enter x and y to see the full input.')}
 }
 function select(model){
   selected=model;each('[data-assume]',b=>b.setAttribute('aria-pressed',String(model===b.dataset.assume)))
   show('Margin',T.usesEnds(model))
   get('EtaLabel').firstChild.nodeValue='Maximum absolute error '+(model==='band'?'on the entire circle':'at the two crossings')+' ± metres'
   put('MarginText',model==='band'?'Use a target at depth 1, where x + y = 4. The rule in this desk covers this line.':'At depth 1, both points together give the same guarantee as the whole circle. To try a different depth, set x = 4 and y = 1.')
   get('Freeze').disabled=!model
 }
 for(const key of ['X','Y'])get(key).oninput=tip
 each('[data-assume]',b=>b.onclick=()=>select(b.dataset.assume))
 guarded('Return',()=>mode(false));guarded('Load',()=>mode(true))
 function dirty(){
   if(res)reset();else clearVerified()
   get('Add').disabled=get('Rows').children.length>=12
 }
 function changeAllowed(){
   return !res||(!val('Note')&&val('Decision')==='open')||confirm('This replaces the current comparison. Keep a saved copy if you want it later. Continue?')
 }
 function line(v={x:'',y:'',center:'',radius:''}){
   const ends=T.usesEnds(held?.spec.model)
   if(get('Rows').children.length===12)return
   const f=item('fieldset','','tlRow')
   for(const [k,name] of [['x','x'],['y','y'],['center','Signed error'],['radius','Radius ±']]){
     const g=item('label',name),x=item('input')
     if(ends&&(k==='x'||k==='y')){x.readOnly=true;x.value=k==='x'?'4':'0'}else x.value=v[k];x.dataset.col=k;x.maxLength=30;x.spellcheck=false
     x.oninput=dirty;g.append(x);f.append(g)
   }
   const drop=item('button','Remove','link')
   drop.onclick=()=>{if(changeAllowed()){f.remove();renumber();dirty()}}
   f.append(drop);get('Rows').append(f);renumber()
 }
 function renumber(){[...get('Rows').children].forEach((f,i)=>f.setAttribute('aria-label','Reading '+(i+1)))}
 function rows(){return [...get('Rows').children].map(f=>Object.fromEntries([...f.querySelectorAll('input')].map(x=>[x.dataset.col,x.value])))}
 function putRows(r){get('Rows').replaceChildren();r.forEach(line);get('Add').disabled=r.length>=12}
 const example=(x,y,center,radius)=>({x,y,center,radius})
 const start=example('4','0','0','0.02')
 const cases={small:[example('4','0','0','0.01')],one:[start],repair:[start,example('13/4','1','0','0.045')],
  outside:[example('4','0','0.019','0.001')],conflict:[start,example('4','0','1','0')],ring:[example('2','2','0','0')],none:[]}
 function take(h){
    reset();held=h;changing=false
    show('Previous',false);put('Prior','');put('PriorReason','')
    const r=h.spec
    put('Short',h.id.slice(0,12)+'…'+h.id.slice(-6))
    put('Target','At '+coords(r.target.xyz)+', is the error within ±'+print(r.limit)+' m?')
    const ends=T.usesEnds(r.model)
    each('[data-band]',b=>b.hidden=ends&&['ring','repair','none'].includes(b.dataset.band))
    put('RowIntro',(ends?'Use one or more readings at A = (4, 0, 1). ':'')+'Enter signed error and the largest possible deviation in metres. All readings concern one unchanged function. A zero radius declares an exact observation.')
    put('Questions','Do all readings concern the same return? Are the error bars reliable? '+(r.model==='direct'?'A different input may have an entirely different error.':ends?'Check the quadratic assumption and your evidence for the '+(r.model==='band'?'whole circle.':'two crossings. A guarantee along one line leaves other positions open.'):'Inspect the degree and exact circle evidence for the actual return. A numerical range alone supplies neither.'))
    put('Hyp',r.assumption+(ends?' Allowance ±'+print(r.allowance)+' m. '+r.source:''));put('Intent',r.purpose);show('Intent',!!r.purpose)
    put('Spec',asJson(r)+'\n'+h.id)
    putRows([]);get('Replay').open=false
    for(const k of ['Source','SourceID','ResultFile','ResultID'])val(k,'')
    mode(false)
 }
 guarded('Freeze',async()=>{
   const draft=()=>({model:selected,x:val('X'),y:val('Y'),delta:val('Delta'),purpose:val('Purpose'),previous:held?.id||null,...(T.usesEnds(selected)?{eta:val('Eta')}:{})})
   const q=draft(),newer=await T.keep(q)
   demand(asJson(q)===asJson(draft()),'The request changed. Freeze it again.')
   if(held&&Object.entries(q).every(([key,v])=>key==='previous'||held.spec[key]===v)){
     changing=false;mode(false);return
   }
   take(newer)
 })
 guarded('Revise',()=>{
    if(!confirm('A fresh tolerance needs a new fingerprint and a new comparison. Save the earlier version before proceeding. Continue?'))return
    changing=true;select(held.spec.model)
    for(const k of ['X','Y','Delta','Purpose'])val(k,held.spec[k.toLowerCase()])
    if(T.usesEnds(selected))val('Eta',held.spec.eta)
    tip();show('Cancel',true);mode(false)
 })
 guarded('Cancel',()=>{changing=false;mode(false)})
 guarded('Add',()=>{if(changeAllowed()){dirty();line();dirty()}})
 function run(){const q=rows();reset();render(T.inspect(held,q))}
 guarded('Check',()=>{if(changeAllowed())run()})
 each('[data-band]',b=>b.onclick=()=>{
   if(processing||!changeAllowed())return
   error('');reset();putRows(cases[b.dataset.band])
   try{run()}catch(e){error(e.message)}
 })
 const titles={within:'Every compatible result is within tolerance',outside:'Every compatible result is outside tolerance',
     mixed:'Both a pass and a miss still fit',unbounded:'No finite guarantee at this input',inconsistent:'These readings cannot all hold'}
 function drawRange(range,limit){
   // This layer is illustrative. The signed fraction comparisons above stay exact.
   const n=s=>{let [x,y='1']=s.split('/');let r=Number(x)/Number(y);if(Number.isFinite(r))return r;const f=v=>{const u=v.replace('-','');return [Number(u.slice(0,12)),Math.max(0,u.length-12)]};const [a,b]=f(x),[c,d]=f(y);return (x[0]==='-'?-1:1)*a/c*10**(b-d)}
   const a=n(range[0]),b=n(range[1]),r=n(limit),bound=Math.max(Math.abs(a),Math.abs(b),r)||1
   function bar(name,x,y){
      const el=get(name)
      el.style.left=(50+48*x/bound)+'%';el.style.width=(48*(y-x)/bound)+'%'
   }
   bar('AcceptBand',-r,r);bar('TrueBand',a,b)
 }
 function render(r){
   res=r
   const plane=r.model==='plane',ends=T.usesEnds(r.model),ch=r.chord,conflict=r.conflict,unknown=r.status==='unbounded',limit=print(r.limit)
   get('Report').dataset.status=r.status
   put('Status',ends?(r.model==='band'?'Whole circle assumed':'Two crossings assumed'):plane?'Conditional on the PAL model':'Direct measurements only')
   put('Verdict',titles[r.status])
   put('Why',conflict?('Conflict in '+(conflict.rows.length===1?'row ':'rows ')+conflict.rows.join(' and ')+'. '+conflict.explanation+' No conclusion about tolerance follows.'):
        unknown?'The evidence still permits every real error at the target.':
        'The largest absolute error allowed by these assumptions is '+metric(r.price)+'. Your chosen limit is '+limit+' m. '+(r.status==='mixed'?'That leaves a real choice between seeking more evidence and living with the uncertainty.':'Equality at the limit counts as within tolerance.'))
   show('Range',!!r.interval)
   if(r.interval){
      put('RangeText','Possible errors '+exact(r.interval)+' m')
      put('Worst','Accepted ±'+limit+' m')
      drawRange(r.interval,r.limit)
   }
   const container=get('Witnesses');container.replaceChildren()
   show('Witnesses',!conflict)
   for(const [key,name] of [['passExample','One possible pass'],['failExample','One possible miss']]){
      const w=r[key];if(!w)continue
      const block=item('section','','answer'+(w.within?'':' warn'))
      block.append(item('strong',name),item('h3',print(w.returned)+' m'),item('p','Error '+print(w.targetError)+' m. '+(plane?'Use error '+print(w.sourceError)+' m at A.':'Keep all measured inputs consistent.')))
      if(ends){
         block.lastChild.textContent='Error '+print(w.targetError)+' m. At A use '+print(w.sourceError)+' m.'
         block.append(item('p','At the two crossings use '+w.ends.map(print).join(' and ')+' m.'+(w.tilt==='0'?'':' Add ('+w.tilt+')·(z − 1).'),'note'))
      }
      if(plane)block.append(item('p','One formula is x/2 + ('+w.coefficientOfQ+')·Q.','note'))
      container.append(block)
   }
   put('Cost',conflict?'Start by checking the highlighted readings, their units and whether they came from one unchanged return.':!plane?
        'Only measurements at this same input constrain the requested error. Contradictions at other inputs still matter.':
        r.targetRate==='0'?'The target is on the circle. Exact agreement there is an assumption of this model.':
        'An error at A is multiplied by '+print(r.targetRate)+' at your target. To guarantee this tolerance, the largest magnitude still possible at A must be no more than '+T.boundAtA(r.limit,r.targetRate)+' m.')
   put('Explanation',plane?'A = (4, 0, 1). Put Q = 2(x² + y² + z²) − 9x on the plane. Every permitted error here is a constant times Q, and Q(A) = −2. Divide each signed reading interval by its factor −Q/2. Reverse its endpoints for negative factors. Intersect the resulting intervals for the single error at A. A zero factor requires a reading compatible with zero.':'Group readings by exact input. Intersect their closed intervals. Distinct positions have independent errors in this model.')
   put('SourceCol',plane?'Possible error at A':'Local interval')
   if(ends){
      put('SourceCol','Possible error at A')
      if(!conflict){
       put('Cost',!ch.on?'Outside the line, adding k·(z − 1) preserves every value on it while allowing any requested error here. This freedom relies on only bounding the two crossings.':
        ch.fixedTooLarge?'Even exact agreement at both crossings cannot guarantee your tolerance with these source readings.':
        ch.maxEta===null?'The requested input is the source itself. The circle allowance does not change this answer.':
        'The largest allowance that still guarantees this tolerance is '+metric(ch.maxEta)+'. This is the same with a bound at both crossings or on the entire circle.')
       put('Explanation',!ch.on?'Both crossings and A have z = 1. Every term k·(z − 1) vanishes there. For a desired error y at your input, choose k to make up the difference.':
         'In order, multiply the errors at (2, 2, 1), (17/4, −1/4, 1) and A by '+ch.point.map(print).join(', ')+'. Add the results. The two crossings contribute a radius of '+print(ch.contribution[0])+' m and A contributes '+print(ch.contribution[1])+' m. Every possible line under the two checks also has a representative obeying the whole circle bound. This does not verify the original function at the other circle points.')
      }
   }
   const table=get('Data');table.replaceChildren()
   for(const o of r.observed){
      const tr=item('tr')
      if(conflict?.rows.includes(o.index))tr.className='tlConflict'
      for(const s of [o.index,coords(o.position),exact(o.signed),print(o.rate),o.converted?exact(o.converted):'Factor zero'])tr.append(item('td',s))
      table.append(tr)
   }
   put('Dependencies',r.endpoints?'The tight lower bound comes from row '+r.endpoints.lower+' and the tight upper bound from row '+r.endpoints.upper+'. Repeated copies do not make either bound tighter.':'No pair of finite bounds is claimed here.')
   put('Exact',asJson(r))
   get('Derivation').open=!!conflict
   show('Report',true)
   if(get('Verdict').getBoundingClientRect().bottom>innerHeight)get('Report').scrollIntoView({block:'start'})
 }
 const tell=(prefix,id,raw,stamp)=>writeFile(prefix+'-'+id.slice(0,10)+(stamp?'.txt':'.json'),stamp?id+'\n':asJson(raw),stamp?'text/plain':'application/json')
 for(const [name,stamp] of [['Request',false],['Pin',true]])guarded(name,()=>tell('error-request',held.id,held.spec,stamp))
 for(const [name,stamp] of [['SaveReport',false],['ReportPin',true]])guarded(name,async()=>{
   const counter=rev,current=res
   const rc=await T.receipt(held,current,val('Decision'),val('Note'))
   demand(current===res&&counter===rev,'The comparison changed. Save again.')
   tell('error-reading',rc.pin,rc.body,stamp)
 })
 async function read(k){
    const f=get(k).files[0];demand(f&&f.size<=180000,'Choose a small Claim Window file.')
    return new TextDecoder('utf-8',{fatal:true,ignoreBOM:true}).decode(await f.arrayBuffer())
 }
 for(const k of ['Source','Result']){
   guarded(k+'Button',()=>get(k+'Stamp').click())
   guarded(k+'Stamp',async()=>{clearVerified();val(k+'ID','');const token=rev;const t=(await read(k+'Stamp')).trim();demand(token===rev,'The fingerprint input changed. Check again.');demand(/^[a-f0-9]{64}$/.test(t),'Choose a fingerprint.');val(k+'ID',t);val(k+'Stamp','');clearVerified()},'change')
 }
 for(const k of ['Decision','Note','ResultID','ResultFile','ResultStamp','Source','SourceID','SourceStamp']){
    for(const e of k.endsWith('Stamp')?['input']:['input','change'])get(k).addEventListener(e,clearVerified)
 }
 guarded('Restore',async()=>{
   clearVerified();const counter=rev,pin=val('SourceID').trim()
   const request=await T.reopen(await read('Source'),pin)
   demand(counter===rev,'Request changed. Recheck.')
   if((held||selected)&&!confirm('Replace the tolerance request and notes in this tab?'))return
   take(request)
 })
 guarded('Verify',async()=>{
   clearVerified();const counter=rev,pin=val('ResultID').trim()
   const checked=await T.verify(held,await read('ResultFile'),pin)
   demand(counter===rev,'Inputs changed during verification. Recheck.')
   if(!changeAllowed())return
   reset();putRows(checked.result.observed.map(o=>o.input));render(checked.result)
   prior('This is the choice recorded in the comparison you opened. Your own decision starts open.',checked.human)
   put('Confirmed','The numbers reproduce. The previous choice is shown separately.');show('Confirmed',true)
   get('Confirmed').scrollIntoView({block:'nearest'})
 })
