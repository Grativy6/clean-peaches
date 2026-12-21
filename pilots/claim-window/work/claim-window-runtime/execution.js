'use strict'
function makeRunDesk(record,api,desk,straight){
 const {demand,sha,asJson}=api
 const enc=new TextEncoder(),hashText=s=>sha(enc.encode(s))
 const words=new DataView(new ArrayBuffer(8))
 const hex=x=>{words.setFloat64(0,x,false);return words.getBigUint64(0).toString(16).padStart(16,'0')}
 const G=1n<<1074n
 // Return the exact signed count of 2^-1074 units in a finite binary64 value.
 function units(x){
   demand(Number.isFinite(x),'Expected a finite binary64 value.')
   words.setFloat64(0,x,false)
   const b=words.getBigUint64(0),sign=b>>63n?-1n:1n,field=b>>52n&2047n,m=b&((1n<<52n)-1n)
   return sign*(field===0n?m:((1n<<52n)+m)<<(field-1n))
 }
 function reduced(n,e){
   if(n===0n)return '0'
   const k=Math.min(e,(n&-n).toString(2).length-1)
   return String(n>>BigInt(k))+(k===e?'':'/'+String(1n<<BigInt(e-k)))
 }
 const text=x=>Object.is(x,-0)?'-0':String(x)
 const raw=base=>Uint8Array.from(atob(base),s=>s.charCodeAt(0))
 const vec=(v,w)=>v.length===w.length&&v.every((x,i)=>Object.is(x,w[i]))
 const data=record.programs,proof=record.proof
 const table=data.rows.map(([x,y,z,a,b])=>[x/4,a?-0:y/4,b?-0:z/4])
 const idOf=v=>table.findIndex(w=>vec(v,w))+1
 const scenarios=['smooth','swap','off','turn:-90','turn:53.13010235415598',...Array.from({length:360},(_,i)=>'turn:'+i)]
 const laws=['WindowBridge.BinaryCircle.all_twelve','WindowBridge.BinaryCircle.omitted_case','WindowBridge.BinaryCircle.binary64_boundary']
 const ready=async()=>{
   await desk.ready
   demand(proof.source===data.source&&laws.every(t=>proof.names.includes(t))&&table.length===12,'The scope proof or ticket table changed.')
   demand(new Set(table.map(v=>v.map(hex).join())).size===12,'Repeated program input.')
 }
 function observation(scope,label,v,x,outside=false){
   const [a,b,c]=v.map(units),p=2n*a+2n*b+c-9n*G,e=2n*(a*a+b*b+c*c)-9n*a*G
   const circle=p===0n&&e===0n,plane=p===0n
   const t=idOf(v)
   demand(circle===!!t,'The exact input and the ticket inventory disagree.')
   const inScope=scope==='space'||(scope==='plane'?plane:circle)
   const y=units(x),diff=2n*y-a
   const [x0,y0,z0]=v
   return {label,xyz:v.map(text),input:v.map(hex),output:hex(x),value:text(x),expected:reduced(a,1075),
      difference:reduced(diff,1075),equal:diff===0n,planeGap:reduced(p,1074),circleGap:reduced(e,2148),
      circle,plane,ticket:t||null,inScope,
      floatCircle:2*x0+2*y0+z0===9&&2*(x0*x0+y0*y0+z0*z0)===9*x0,diagnostic:outside}
 }
 function identifyLabel(pin){
   return Object.keys(data.artifacts).find(name=>data.artifacts[name].sha===pin)||'user'
 }
 async function select(bytes){
    await ready()
    demand(bytes instanceof Uint8Array&&bytes.length>0&&bytes.length<=600000,'Use PAL Room 00 or an arithmetic module of at most 4 KiB.')
    const copy=new Uint8Array(bytes),pin=await sha(copy)
    let wasm=copy
    const html=pin===data.page
    if(html){
       const m=new TextDecoder('utf-8',{fatal:true}).decode(copy).match(/const binary="([a-zA-Z0-9+/=]+)"/)
       demand(m,'Room module missing.');wasm=raw(m[1])
    }
    const binary=await sha(wasm),key=identifyLabel(binary)
    demand(!html||key==='pal','Unexpected engine in the room.')
    if(key!=='pal'&&wasm.length>4096)throw Error('Different room or unsupported program. Nothing was run.')
    const parser=key==='pal'?null:straight(wasm)
    return {wasm,parser,identity:{key,kind:parser?'function':'room',binary,bytes:wasm.length,selected:pin,container:html?'PAL-Room-00.html':'Wasm'}}
 }
 function builtIn(name){
   demand(Object.hasOwn(data.artifacts,name),'Choose a built-in program.')
   return raw(data.artifacts[name].base64)
 }
 function getVM(bytes){
    const module=new WebAssembly.Module(bytes)
    demand(WebAssembly.Module.imports(module).length===0,'No host imports are supported.')
    return new WebAssembly.Instance(module).exports
 }
 function ask(vm,s){
    const b=enc.encode(s)
    demand(b.length<512,'Invalid PAL query.')
    const ptr=vm.input()
    new Uint8Array(vm.memory.buffer,ptr,b.length).set(b)
    const n=vm.run(b.length)
    demand(n>0&&n<=150000,'Room returned an unsupported record.')
    const response=new Uint8Array(vm.memory.buffer,vm.output(),n).slice()
    const value=JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(response))
    return {response,value}
 }
 function same(a,b){return Array.isArray(a)&&vec(a,b)}
 async function observeRoom(vm,scope,law,save=null){
   const mirror=save?.cfg.scene==='mirror'
   const arg=(save?'--scene '+save.cfg.scene+' ':'')+'--law '+law+' '
   const calls=[ask(vm,arg+'trace'),ask(vm,arg+'inspect B --event 1 --after'),ask(vm,arg+'inspect B --tick 125')]
   const [r,c,f]=calls.map(v=>v.value)
   if(save)demand(JSON.stringify(r)===save.snapshot,'The PAL save disagrees with a fresh execution. No conclusion was issued.')
   const e=r.event,at=e.after[1],end=r.frames[125][1]
   demand(r.solver==='pal.sphere.1'&&r.frames.length===126&&r.dt_s===0.008&&r.e===1&&same(r.g,[0,0,0])&&
     same(r.m,[1,1])&&same(r.r,[0.75,0.75])&&r.units.p==='m'&&r.units.v==='m/s'&&
     same(r.initial[0].p,[-3.25,-1,mirror?0.5:-0.5])&&same(r.initial[0].v,[4.5,0,0])&&
     same(r.initial[1].p,[0,0,0])&&same(r.initial[1].v,[0,0,0]),'Different scene or solver.')
   demand(e.time===0.5&&c.time===e.time&&c.side==='after'&&f.tick===125&&f.time===1&&c.run===r.run&&f.run===r.run&&
     c.body==='B'&&f.body==='B'&&at.id==='B'&&end.id==='B'&&same(at.p,[0,0,0])&&
     same(c.v,at.v)&&same(c.p,at.p)&&same(f.p,end.p)&&same(f.v,end.v)&&same(end.v,at.v),'The time, side or two PAL queries disagree.')
   demand(r.frames.slice(63).every(s=>same(s[1].v,at.v)),'Blue changed velocity in free flight.')
   const o=observation(scope,law,at.v,end.p[0])
   return {...o,run:r.run,time:[e.time,f.time],smooth:same(at.v,[2,2,mirror?-1:1]),responses:await Promise.all(calls.map(c=>sha(c.response)))}
 }
 async function readSnapshot(raw){
    demand(typeof raw==='string'&&raw.length>0&&raw.length<=262144,'Use the Save command in PAL Room 00.')
    const doc=JSON.parse(raw)
    demand(doc&&JSON.stringify(doc)===raw,'Expected the original compact PAL save. Duplicated keys or reformatting are unsupported.')
    const {bookmark,...snapshot}=doc
    const cfg=bookmark?.cfg
    demand(cfg&&Object.keys(cfg).sort().join(',')==='a,b,e,g,law,scene'&&cfg.a===1&&cfg.b===1&&cfg.e===1&&cfg.g===0&&
       ['reference','mirror'].includes(cfg.scene)&&typeof cfg.law==='string'&&cfg.law.length<50&&
       /^(smooth|off|swap|turn:-?(?:0|[1-9][0-9]{0,2})(?:[.][0-9]+)?(?:e[+-]?[0-9]+)?)$/.test(cfg.law)&&
       (!cfg.law.startsWith('turn:')||Math.abs(Number(cfg.law.slice(5)))<=360),'This replay needs the reference or mirror room with unit masses, unit restitution and zero gravity.')
    demand(Object.keys(bookmark).sort().join(',')==='cfg,selected,side,tick'&&Number.isInteger(bookmark.tick)&&bookmark.tick>=0&&bookmark.tick<=125&&
       [0,1].includes(bookmark.selected)&&['','before','after'].includes(bookmark.side),'Invalid bookmark.')
    return {cfg,snapshot:JSON.stringify(snapshot),identity:{digest:await hashText(raw),scene:cfg.scene,law:cfg.law,frames:126}}
 }
 async function execute(held,bytes,onProgress=()=>{},trace=null){
    await ready()
    const h=await desk.reopen(asJson(held.spec),held.id)
    const {identity,wasm,parser}=await select(bytes)
    const vm=getVM(wasm),scope=h.spec.domain
    const list=[]
    const save=trace===null?null:await readSnapshot(trace)
    if(save){
       demand(!parser,'Reopen a PAL save with the PAL room module.')
       list.push(await observeRoom(vm,scope,save.cfg.law,save))
    }else if(parser){
       const probes=table.map((v,i)=>['case '+(i+1),v])
       probes.push(['plane point',[4,0,1]],['half step',[Number.MIN_VALUE,4.5,-2*Number.MIN_VALUE]],['zero vector',[0,0,0]])
       for(const [label,v] of probes){
          const ref=parser.evaluate(v)
          const x=vm.lastX(...v)
          demand(Object.is(ref,x),'The module and instruction reader disagree.')
          list.push(observation(scope,label,v,x,list.length>=12))
       }
    }else{
       for(const law of scenarios){
          list.push(await observeRoom(vm,scope,law))
          if(list.length%32===0)await onProgress(list.length,scenarios.length)
       }
    }
    const tested=list.filter(t=>t.inScope)
    const failed=tested.filter(t=>!t.equal)
    const seen=[...new Set(list.map(t=>t.ticket).filter(Boolean))].sort((a,b)=>a-b)
    const sampleAngles=parser?[]:list.slice(5)
    const status=failed.length?'counterexample':!parser?'observed':scope==='circle'&&seen.length===12?'covered':'partial'
    const totals={runs:list.length,considered:tested.length,agree:tested.length-failed.length,fail:failed.length,
       distinct:seen,geometric:new Set(list.filter(t=>t.circle).map(t=>t.xyz.map(Number).join(','))).size,
       angleSweep:sampleAngles.length?{total:sampleAngles.length,floatCircle:sampleAngles.filter(o=>o.floatCircle).length,
          exactCircle:sampleAngles.filter(o=>o.circle).length,matching:sampleAngles.filter(o=>o.equal).length}:null}
    const body={format:'claim-window.execution/1',request:h.id,domain:scope,target:h.spec.target,
      expression:h.spec.originalDigest,rule:proof.replay.raw,identity,
      ...(save?{snapshot:save.identity}:{}),
      experiment:save?'PAL-00-saved-trace-v1':parser?'lastX-straight-f64-v1':'PAL-00-paired-queries-v1',
      scope:parser?'Three finite binary64 inputs, one finite binary64 output. The twelve cases exhaust exact circle values with both signs of zero.':'The observed PAL 0.1.0 responses. Several program inputs can return the same velocity.',
      instructions:parser?parser.display:null,totals,status,rows:list}
    const data=asJson(body)
    demand(data.length<1500000,'The run record exceeds this reader limit.')
    return {body,raw:data,pin:await hashText(data)}
 }
 async function verify(h,bytes,s,pin,progress,trace=null){
    demand(typeof s==='string'&&s.length<1500000&&/^[0-9a-f]{64}$/.test(pin)&&await hashText(s)===pin,'The run fingerprint does not match.')
    const original=JSON.parse(s)
    demand(original?.format==='claim-window.execution/1'&&original.request===h.id,'A different request was used.')
    const b=new Uint8Array(bytes)
    demand(original.identity?.selected===await sha(b),'These are different program bytes. Select the original file.')
    demand((original.snapshot?.digest??null)===(trace===null?null:await hashText(trace)),'Select the same PAL save or return to the full sweep.')
    const run=await execute(h,b,progress,trace)
    demand(s===run.raw&&pin===run.pin,'The observed outputs or saved claims did not reproduce.')
    return run
 }
 return {execute,verify,builtIn,select}
}
if(typeof module!=='undefined')module.exports={makeRunDesk}
