// Pure data reader. One implementation for this tab and the command-line replay.
// The file's proof terms are for the two Lean checkers, never evaluated here.
function demand(ok,message){ if(!ok)throw Error(message) }
const bytesOf=s=>new TextEncoder().encode(s)
async function sha(bytes){
  demand(globalThis.crypto?.subtle,'This device cannot fingerprint a file here.')
  const a=new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))
  return Array.from(a,n=>n.toString(16).padStart(2,'0')).join('')
}
const asJson=x=>JSON.stringify(x,null,2)+'\n'
const hashOf=x=>sha(bytesOf(asJson(x)))
const limit=160*1024*1024
function part(arr,i){
  demand(Number.isSafeInteger(i)&&i>=0&&i<arr.length,'Unknown Lean reference.')
  return arr[i]
}
function exactName(s){return JSON.stringify(s.split('.'))}
function parseData(s){
  const doc=JSON.parse(s)
  // Stay within the exact JSON dialect emitted by the pinned exporter / our own writer.
  // In particular do not silently take the last value of a duplicate key.
  demand(JSON.stringify(doc)===s,'Use compact JSON with unique fields as emitted by leanexport.')
  return doc
}
async function parseLean(bytes,pause){
  demand(bytes.byteLength>0&&bytes.byteLength<=limit,'Select a Lean export up to 160 MiB.')
  const text=new TextDecoder('utf-8',{fatal:true}).decode(bytes)
  let pos=0, count=0, header=null
  // Only retain row offsets for expressions. Read the small, requested subgraphs on demand.
  const positions=new Uint32Array(Math.min(Math.ceil(text.length/10),4200000))
  const names=[[]], levels=[['zero']], decls=new Map(), axioms=[]
  function add(kind,d){
    const name=JSON.stringify(part(names,d.name))
    demand(!decls.has(name),'Duplicate declaration in the Lean export.')
    decls.set(name,{kind,d})
    if(kind==='axiom')axioms.push(name)
  }
  let lastPause=0
  while(pos<text.length){
    let next=text.indexOf('\n',pos)
    if(next<0)next=text.length
    const raw=text.slice(pos,next).replace(/\r$/,'')
    demand(raw.length>0&&raw.length<=8000000,'Invalid Lean export line.')
    const r=parseData(raw)
    const keys=Object.keys(r)
    if(!header){
      header=r.meta
      demand(keys.length===1&&header?.format?.version==='3.1.0'&&typeof header?.lean?.githash==='string','Expected a Lean 3.1.0 export header.')
    }else if('ie' in r){
      demand(keys.length===2&&r.ie===count&&count<positions.length,'Out-of-order or excessive expressions.')
      positions[count++]=pos
    }else if('in' in r){
      const p=r.str||r.num
      const base=part(names,p.pre)
      demand(keys.length===2&&r.in===names.length&&base.length<256&&(typeof r.str?.str==='string'||Number.isSafeInteger(r.num?.i)),'Invalid name table.')
      names.push([...base,r.str?r.str.str:r.num.i])
    }else if('il' in r){
      demand(r.il===levels.length&&keys.length===2,'Invalid level table.')
      levels.push(r)
    }else{
      demand(keys.length===1,'Ambiguous declaration.')
      const k=keys[0]
      if(k==='inductive'){
        for(const cls of ['types','ctors','recs'])for(const d of r[k][cls])add(cls,d)
      }else{
        demand(['thm','def','opaque','axiom','quot'].includes(k),'Unsupported declaration.')
        add(k,r[k])
      }
    }
    pos=next+1
    if(pause&&pos-lastPause>4800000){await pause(pos/text.length);lastPause=pos}
  }
  demand(header&&count>0&&decls.size>0,'Incomplete export.')
  function expr(id){
    demand(Number.isSafeInteger(id)&&id>=0&&id<count,'Missing expression.')
    const from=positions[id], to=text.indexOf('\n',from)
    return JSON.parse(text.slice(from,to<0?text.length:to))
  }
  return {header,decls,axioms,expr,names,levels}
}

// Number each term by structural content in deterministic postorder. Ignore the
// exporter's table numbers, binder labels and sharing. Retain bound indices,
// binder modes, universes, typed constants and every premise. No proof hashes.
function signature(data,decl,expectedKind,template){
  const {expr,names,levels}=data
  const params=decl.levelParams
  const table=[],interned=new Map(),memo=new Map(),lv=new Map([[0,['zero']]])
  function level(i){
    if(lv.has(i))return lv.get(i)
    const u=part(levels,i)
    let val
    if('succ' in u)val=['succ',level(u.succ)]
    else if('param' in u){
      const at=params.indexOf(u.param)
      demand(at>=0,'Unbound universe parameter.')
      val=['param',at]
    }else{
      const op='max' in u?'max':'imax'
      demand(u[op]?.length===2,'Unknown universe.')
      val=[op,...u[op].map(level)]
    }
    lv.set(i,val)
    return val
  }
  function term(i,outer=false){
    if(!outer&&memo.has(i))return memo.get(i)
    const r=expr(i), op=Object.keys(r).find(k=>k!=='ie'), x=r[op]
    let node
    switch(op){
      case 'bvar': case 'natVal': case 'strVal': node=[op,x];break
      case 'sort':node=[op,level(x)];break
      case 'const':{
        const name=part(names,x.name)
        // Lean sometimes outlines the proof that a numeral's instance is legal.
        // Inline its actual closed body instead of dropping the argument.
        if(x.us.length===0&&['CollisionRing','WindowBridge','PalRoom'].includes(name[0])&&
          /^_proof_[0-9]+$/.test(name.at(-1))){
          const helper=data.decls.get(JSON.stringify(name))
          demand(helper?.kind==='thm'&&!helper.d.levelParams.length&&helper.d.value<i,
                 'Expected a previously defined closed proof helper.')
          const index=term(helper.d.value)
          memo.set(i,index)
          return index
        }
        node=[op,name,x.us.map(level)];break
      }
      case 'app':node=[op,term(x.fn),term(x.arg)];break
      case 'proj':node=[op,part(names,x.typeName),x.idx,term(x.struct)];break
      case 'letE':node=[op,x.nondep,term(x.type),term(x.value),term(x.body)];break
      case 'forallE':case 'lam':{
        // In a proposition template, Lean abstracts section variables as lambdas.
        const wrap=outer&&op==='lam'
        node=[wrap?'forallE':op,x.binderInfo,term(x.type),term(x.body,wrap)]
        break
      }
      default:throw Error('Unexpected term in a requested statement.')
    }
    const key=JSON.stringify(node)
    if(!interned.has(key)){
      demand(table.length<60000,'Statement too large.')
      interned.set(key,table.push(node)-1)
    }
    const id=interned.get(key)
    if(!outer)memo.set(i,id)
    return id
  }
  const roots=expectedKind==='def'?[term(decl.type),term(decl.value)]:
    [template?term(decl.value,true):term(decl.type)]
  return ['cw-lean-2',expectedKind,params.length,roots,table]
}
async function inspectLean(bytes,targets,template=false,pause=null){
  const raw=await sha(bytes), data=await parseLean(bytes,pause), rows=[]
  for(const t of targets){
    const item=data.decls.get(exactName(t.name))
    const row={name:t.name,kind:item?.kind||'absent'}
    if(item&&item.kind===(template?'def':t.kind)){
      if(item.kind==='def')demand(item.d.safety==='safe','Expected safe definitions.')
      const graph=signature(data,item.d,t.kind,template)
      row.digest=await sha(bytesOf(JSON.stringify(graph)))
      if(template)row.kind=t.kind
    }
    rows.push(row)
  }
  return {raw,lean:data.header.lean.githash,axioms:data.axioms.sort(),rows}
}
function compareLean(request,actual){
  const rows=request.targets.map((t,i)=>{
    const r=actual.rows[i]
    demand(t.name===r?.name,'Response inventory is out of order.')
    const state=r.kind==='absent'?'missing':r.kind!==t.kind?'wrong kind':r.digest!==t.digest?'changed':'match'
    return {name:t.name,kind:t.kind,state,expected:t.digest,received:r.digest||null}
  })
  const extra=actual.axioms.filter(a=>!request.allowedAxioms.includes(a))
  const leanMatches=actual.lean===request.lean
  return {matches:rows.every(t=>t.state==='match')&&leanMatches&&!extra.length,leanMatches,extra,rows}
}
if(typeof module!=='undefined')module.exports={inspectLean,compareLean,hashOf,asJson,demand,sha}
