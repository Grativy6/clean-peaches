// Formula checks use a separate, single-definition task. The PAL report remains unchanged.
const fj=makeFormulaJobs(desk,POLICY,{asJson,demand,sha,parser:makePolynomialDesk})
let latestJob=null,formulaVersion=0,later=null,laterVersion=0
function invalidateJob(clear=false){
 formulaVersion++;latestJob=null;show('fResults',false)
 if(clear)for(const id of ['fInput','fTaskFile','fTaskPin','fPinFile'])value(id,'')
}
function invalidateLater(){
 laterVersion++;later=null;show('laterSaved',false)
 if(result)say('laterFreeze','Freeze a new '+label(txt('dNext')).toLowerCase()+' request')
}
function resetExtension(){
 invalidateJob(true);invalidateLater()
 value('laterPurpose','');get('laterOption').open=false
}
function formulaScreen(){
 mode('equation')
 say('dmTitle','Does this formula agree?')
 say('dmLead','Compare a returned rule with the saved position on exactly the inputs you chose.')
 say('fScope',label(frozen.spec.domain)+'  /  '+small(frozen.id))
 window.scrollTo(0,0)
}
listen('fStart',formulaScreen)
