'use strict'
const quantity='WindowBridge.discarded_distance',position='WindowBridge.lastX'
const target=(title,state,by)=>({name:quantity,kind:'thm',title,state,by})
const formula=(title,state,by)=>({name:position,kind:'def',title,state,by})
const shapes={
 Original:target('q = 81/8','same',['anchor','specialization']),
 WithTrue:target('True → q = 81/8','equivalent',['guard_iff','true_guard','transport_true']),
 WithDenial:target('(q ≠ 81/8) → q = 81/8','equivalent',['guard_iff','denial_guard','transport_denial']),
 WithScale:target('8q = 81','equivalent',['scaled_iff','transport_scale']),
 WithDecimal:target('q = 10.125','equivalent',['decimal_iff','transport_decimal']),
 WithAnswer:target('(q = 81/8) → q = 81/8','circular',['circular_iff','circular_witness','not_circular','specialize_circle']),
 WithBound:target('q ≤ 11','weaker',['only_forward','witness_ten','not_recoverable','specialize_bound']),
 OriginalX:formula('bₓ / 2','same',['x_anchor']),
 AddedZero:formula('bₓ / 2 + 0','equivalent',['zero_ext']),
 OnPlane:formula('bₓ / 2 + (2bₓ + 2bᵧ + b_z − 9)','restricted',['on_plane_iff','on_circle','at_zero','changed_function'])
}

// Structural comparison and the proof replay remain independent fields. No user
// file can supply a new rule, change its target, or attest to its own replay.
function compareScope(request,observed,checks,library){
 const base=library.book
 const ok=checks.leanMatches&&!checks.extra.length
 const issues=checks.rows.filter(x=>x.state!=='match')
 const entries=issues.map(row=>{
   let rule=null
   if(row.state==='changed'&&ok){
     const anchor=row.name===quantity?'Original':row.name===position?'OriginalX':null
     if(anchor&&base.rules[anchor]===row.expected){
       rule=Object.keys(shapes).find(tag=>{
         const f=shapes[tag]
         return f.kind===row.kind&&f.name===row.name&&f.state!=='same'&&base.rules[tag]===row.received
       })||null
     }
   }
   const f=rule?shapes[rule]:null
   return {name:row.name,expected:row.expected,received:row.received,rule,
     status:f?.state||(row.state==='changed'?'unreviewed':row.state),
     returned:f?.title||null,theorems:f?.by.map(n=>'WindowBridge.Meaning.'+n)||[]}
 })
 const anchored=base.request===library.pin&&base.lean===request.lean&&library.checks.raw===base.export
 const blocked=entries.some(r=>r.status!=='equivalent')||!ok||!anchored
 const outcome=blocked?'review':entries.length?'equivalent':'literal'
 return {format:'claim-window.pal-meaning/1',request:library.pin,delivery:observed.raw,
    ruleExport:base.export,source:library.source,scope:'PAL-v2 only. All real candidate reports for the squared distance. All velocity vectors for lastX. The named library meanings are assumed.',
    outcome,covered:!blocked,versionAndAxioms:ok,entries}
}

// Optional exact-number explanation in personal comparisons. Units, labels,
// text and inequalities must never inherit an equality from numeric conversion.
function exactNumber(s){
 if(typeof s!=='string'||s.length>600||s.trim()!==s||!/^[-+]?\d+(?:\/[1-9]\d*|\.\d+)?$/.test(s))return null
 const [a,b]=s.split('/')
 if(b)return [BigInt(a),BigInt(b)]
 const [whole,tail='']=a.split('.')
 return [BigInt(whole+tail),10n**BigInt(tail.length)]
}
function explainNumber(row){
 const r=row.received,q=row.expected
 if(!r||!q||q.relation!=='='||r.relation!=='='||q.subject!==r.subject||q.unit!==r.unit||row.changes.length!==1||row.changes[0]!=='value')return null
 const a=exactNumber(q.value),b=exactNumber(r.value)
 if(!a||!b)return null
 return {same:a[0]*b[1]===a[1]*b[0],left:String(a[0]*b[1]),right:String(a[1]*b[0]),basis:'Exact integer products for the two reported numbers only.'}
}
if(typeof module!=='undefined')module.exports={shapes,compareScope,explainNumber,exactNumber}
