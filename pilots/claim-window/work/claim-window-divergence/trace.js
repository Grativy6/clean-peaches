'use strict'
// Re-execute only the known PAL workshop program. External files are never instrumented.
function traceTurns(info,api){
 const {demand,sha,asJson}=api
 const input=new TextEncoder(),read=new TextDecoder('utf-8',{fatal:true})
 const scratch=new DataView(new ArrayBuffer(8))
 function hex(x){
   demand(Number.isFinite(x),'Expected a finite measurement.')
   scratch.setFloat64(0,x,false);return scratch.getBigUint64(0,false).toString(16).padStart(16,'0')
 }
 function value(s){scratch.setBigUint64(0,BigInt('0x'+s),false);return scratch.getFloat64(0,false)}
 const same=(a,b)=>asJson(a)===asJson(b)
 const diff=(a,b)=>a.map((v,i)=>v===b[i]?null:i).filter(x=>x!==null)
 async function open(){
    const code=Uint8Array.from(atob(info.probe.base64),s=>s.charCodeAt(0))
    demand(await sha(code)===info.probe.copy,'Different diagnostic module.')
    const vm=new WebAssembly.Instance(new WebAssembly.Module(code)).exports
    function ask(law,cmd){
       const b=input.encode('--law '+law+' '+cmd)
       const p=vm.input();new Uint8Array(vm.memory.buffer,p,b.length).set(b)
       const n=vm.run(b.length),raw=new Uint8Array(vm.memory.buffer,vm.output(),n).slice()
       return {raw,data:JSON.parse(read.decode(raw))}
    }
    function observe(row,mode=0,cmd='trace'){
       const s=row.values
       vm.calls.value=0
       vm.useSin.value=mode&1;vm.useCos.value=mode&2
       vm.sinInput.value=mode&1?value(s[3]):0
       vm.cosInput.value=mode&2?value(s[4]):0
       let {data,raw}=ask(row.law,cmd)
       demand(vm.calls.value===(s?1:0),'Unexpected number of candidate calls at '+row.law)
       const vals=s?info.probe.sequence.map(key=>hex(vm[key].value)):null
       let end=null
       if(cmd==='trace'){
          end=[...data.event.after[1].v,data.frames[125][1].p[0]].map(hex)
          if(s){
             const ring=data.event.ring
             demand(same(vals.slice(5,14),[...ring.center,...ring.x,...ring.y].map(hex)),'Basis mismatch.')
             demand(same(vals.slice(23,26),end.slice(0,3)),'Outgoing velocity mismatch.')
          }
       }
       return {vals,end,raw}
    }
    return observe
 }
 async function compare(baseline,tick=()=>{}){
    demand(baseline.identity?.binary===info.probe.original&&baseline.rows.length===365&&!baseline.snapshot,'Run the fixed original sweep first.')
    const vm=await open(),result=[]
    for(let i=0;i<baseline.rows.length;i++){
       const original=baseline.rows[i],ref=info.native.rows[i]
       demand(original.label===ref.law,'The test inputs differ.')
       const wasm=vm(ref)
       demand(same([...original.input,original.output],wasm.end),'Instrumented output drift.')
       const samples=[wasm,...['inspect B --event 1 --after','inspect B --tick 125'].map(c=>vm(ref,0,c))]
       const pins=await Promise.all(samples.map(a=>sha(a.raw)))
       demand(same(pins,original.responses)&&samples.every(a=>same(a.vals,wasm.vals)),'Original responses or diagnostic calls differ.')
       if(!ref.values){
         demand(same(wasm.end,ref.end),'A non-turn control differs.')
         continue
       }
       const v=ref.values,d=diff(v,wasm.vals)
       const trig=d.filter(n=>n===3||n===4)
       demand(!d.some(n=>n<3||n>=5&&n<14),'An earlier input has changed. No attribution.')
       const outward=diff(ref.end,wasm.end)
       demand((trig.length>0||d.length===0&&outward.length===0),'A later operation differs without a trig difference.')
       const item={law:ref.law,wasm:wasm.vals,output:wasm.end,first:trig.map(k=>info.probe.sequence[k]),changed:d,visible:outward,swaps:null}
       if(trig.length){
           const swaps=[1,2,3].map(k=>vm(ref,k))
           demand(same(swaps[2].vals.slice(14),v.slice(14))&&same(swaps[2].end,ref.end),'The intervention did not recover native arithmetic.')
           item.swaps=swaps.map(r=>r.end)
       }
       result.push(item)
       if(i%40===0)await tick(i)
    }
    return result
 }
 const digest=x=>sha(input.encode(x))
 function explain(law,computed){
    const index=computed.findIndex(d=>d.law===law)
    demand(index>=0,'Choose a measured turn.')
    const d=computed[index],n=info.native.rows[index+3]
    demand(n.law===law,'Different native input.')
    const bound=info.bounds.find(p=>p.law===law)
    const exact=info.requested.rows.find(p=>p.law===law)
    const shared=info.shared.find(p=>p.law===law)
    const trig=d.first[0]||shared?.kind||null
    const slot=trig==='sine'?3:trig==='cosine'?4:null
    return {d,n,bound,exact,shared,trig,slot}
 }
 async function diagnose(run,tick){
   demand(run?.pin===await digest(asJson(run.body)),'Run bytes changed.')
   demand(run.body.experiment==='PAL-00-paired-queries-v1','Use the full room sweep for this comparison.')
   const measured=await compare(run.body,tick)
   const hashes={}
   for(const [name,data] of Object.entries({measured,native:info.native,probe:info.probe,bounds:info.bounds,requested:info.requested,shared:info.shared})){
      hashes[name]=await digest(JSON.stringify(data)+'\n')
      demand(hashes[name]===info.pins[name],'The '+name+' evidence differs. No recorded comparison applies.')
   }
   const changed=measured.filter(d=>d.first.length)
   demand(changed.length===info.bounds.length&&changed.length===info.requested.rows.length,'Different set of observed disagreements.')
   const audit=changed.map(d=>{
       const {n,bound,exact,slot}=explain(d.law,measured)
       demand(bound&&exact&&bound.first===d.first[0]&&same(bound.visible,d.visible)&&d.first.length===1,'Missing bound or different trace.')
       demand(same(d.swaps[slot-3],n.end)&&same(d.swaps[4-slot],d.output),'Changing only the differing result did not reproduce the other reading.')
       return {law:d.law,step:d.first[0],changed:d.changed,visible:d.visible,room:d.wasm[slot],native:n.values[slot],
          finalRoom:d.output,finalNative:n.end,interventions:d.swaps,
          closerAtRadians:bound.nearest,closerAtDegrees:exact.atDegree}
   })
   const summary={traced:measured.length,controls:run.body.rows.length-measured.length,splits:changed.length,
     sine:audit.filter(d=>d.step==='sine').length,cosine:audit.filter(d=>d.step==='cosine').length,
     visible:changed.filter(d=>d.visible.length).length,position:changed.filter(d=>d.visible.includes(3)).length,
     closerRoomDegrees:audit.filter(d=>d.closerAtDegrees==='room').length,
     closerNativeRadians:audit.filter(d=>d.closerAtRadians==='native').length}
   const body={format:'claim-window.first-difference/1',request:run.body.request,run:run.pin,
      shipped:run.body.identity.binary,observedCopy:info.probe.copy,nativeReference:info.native.native,
      observedNative:info.native.instrumented,hashes,proof:info.proof.replay.raw,summary,
      scope:'Fresh room execution and diagnostic copy against recorded native values. First unequal named calculation in the shared turn path. Internal library instructions are outside this comparison.',
      differences:audit,sharedExceptions:info.shared}
   const raw=asJson(body)
   return {body,raw,pin:await digest(raw),measured}
 }
 async function replay(run,raw,pin,tick){
   demand(typeof raw==='string'&&raw.length<150000&&/^[a-f0-9]{64}$/.test(pin)&&await digest(raw)===pin,'Different trace fingerprint.')
   const prev=JSON.parse(raw)
   demand(prev?.run===run.pin&&prev.request===run.body.request,'Reopen the same request and the same room file.')
   const current=await diagnose(run,tick)
   demand(current.raw===raw,'The trace does not reproduce under this build.')
   return current
 }
 return {compare,diagnose,replay,value,hex,explain}
}
if(typeof module!=='undefined')module.exports={traceTurns}
