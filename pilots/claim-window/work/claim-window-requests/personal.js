const askFormat='claim-window.request/1',replyFormat='claim-window.reply/1'
const findNumber='find exact'
const relations=['=','≤','≥','<','>','exact text']
function only(value,names){
  demand(value&&typeof value==='object'&&!Array.isArray(value)&&
    Object.keys(value).sort().join('|')===names.split(' ').sort().join('|'),'Use exactly the fields shown in the template.')
}
function words(x,cap,allowEmpty=false){
  demand(typeof x==='string'&&x.length<=cap&&(allowEmpty||x.trim())&&!/[\u0000-\u0008\u000b-\u001f\u007f\u202a-\u202e\u2066-\u2069]/u.test(x),'Use plain text within the field limits. Fill every required field.')
}
function validateRows(rows,answer=false){
  demand(Array.isArray(rows)&&rows.length<=(answer?48:24)&&(answer||rows.length),'Include between 1 and 24 requested results.')
  const seen=new Set()
  for(const r of rows){
    only(r,'subject relation value unit')
    const open=!answer&&r.relation===findNumber
    words(r.subject,150);words(r.value,600,open);words(r.unit,60,true)
    demand(open?r.value==='':relations.includes(r.relation),'Use a relation from the template.')
    demand(!seen.has(r.subject.trim()),'Each result needs its own unique label.')
    seen.add(r.subject.trim())
  }
}
function checkRequest(task){
  only(task,'format question criteria')
  demand(task.format===askFormat,'This is not a saved personal request.')
  words(task.question,2000);validateRows(task.criteria)
}
function compareReply(task,id,reply){
  checkRequest(task);only(reply,'format request answers')
  demand(reply.format===replyFormat,'Use a Claim Window reply.')
  demand(reply.request===id,'This reply belongs to a different request. Your original is unchanged.')
  validateRows(reply.answers,true)
  const results=task.criteria.map(expected=>{
    const got=reply.answers.find(v=>v.subject===expected.subject)
    const changes=got?['relation','value','unit'].filter(k=>{
      if(expected.relation===findNumber){
        if(k==='relation')return got.relation!=='='
        if(k==='value')return !/^[+-]?\d+(?:\/[1-9]\d*|\.\d+)?$/u.test(got.value)||got.value.trim()!==got.value
      }
      return got[k]!==expected[k]
    }):['missing']
    return {subject:expected.subject,expected,received:got||null,changes}
  })
  const extras=reply.answers.filter(r=>!task.criteria.some(t=>t.subject===r.subject))
  return {matches:results.every(r=>!r.changes.length)&&!extras.length,results,extras}
}
// File comparisons use exact bytes. Readers also reject duplicate JSON keys,
// including escaped spellings of the same key. Reply fields can arrive in any order.
function strictJSON(text){
  demand(typeof text==='string'&&text.length<=200000,'Use a small Claim Window file.')
  const obj=JSON.parse(text)
  const tokens=text.match(/"(?:\\.|[^"\\])*"|[\{\}\[\]:]/g)||[]
  const levels=[]
  for(let i=0;i<tokens.length;i++){
    const token=tokens[i]
    if(token==='{'||token==='[')levels.push(new Set())
    else if(token==='}'||token===']')levels.pop()
    else if(tokens[i+1]===':'){
      const seen=levels.at(-1),key=JSON.parse(token)
      demand(seen&&!seen.has(key),'Repeated field in JSON. Please remove the ambiguity.')
      seen.add(key)
    }
  }
  return obj
}
const showRow=t=>t.subject+' '+(t.relation===findNumber?'= ? (exact number)':(t.relation==='exact text'?'→':t.relation)+' '+t.value)+(t.unit?' '+t.unit:'')
function askText(task,id){
  return ['Please answer this request. Return a JSON reply in the format below.',
    'Include only the claims you actually establish. Report weaker conclusions with the weaker sign. Omit a result if you cannot establish it.',
    'Give the evidence and unresolved points separately. Matching these fields alone does not establish truth.',
    '',task.question,'',...task.criteria.map(showRow),'',
    'Fill in relation, value and unit as strings. Leave the unit empty if there is none.',
    'For an unknown exact number, return = and one integer, fraction (p/q) or decimal. If you only have a bound, say so.',
    'Use one of '+relations.join(', ')+'. Keep the request ID and labels unchanged.',
    asJson({format:replyFormat,request:id,answers:task.criteria.map(t=>({subject:t.subject,relation:'',value:'',unit:''}))})].join('\n')
}
