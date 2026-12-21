from pathlib import Path
import sys, os, re, json, hashlib, subprocess, tempfile,shutil
H=Path(__file__).resolve().parent
ROOT=H.parents[1]
SRC=ROOT/'work/claim-window-meaning'
PRE=ROOT/'work/claim-window-requests'
PRIOR=H.parent/'requests'
sys.path.insert(0,str(PRIOR))
from trials import FILES,digest,require,compare,compile_file,run,emit
from variants import rewrite,cases,TARGET,FUNCTION
PIN='6189e52c35e09748fa7c202da170047d8a0e733b050e73ceab274b3a85b90420'
REQ=PRE/'PAL-v2.request.json'
def read(p):return json.loads(p.read_bytes())
def inputs():
    require(digest(REQ)==PIN==(PRIOR/'kept-before-v2.sha256').read_text().split()[0],'changed request')
    r=read(REQ)
    for name,pin in r['files'].items():require(digest(PRE/'request'/name)==pin,name)
    log=(H.parent/'claim-window/lean.log')
    require(digest(log)==read(H.parent/'two-checkers/observations.json')['baseline_receipt'],'log')
    for file in FILES:require(file.name+' '+digest(file) in log.read_text(),file.name)
    return r
def check_export(tmp,nd,names):
    before=digest(nd)
    first=run(tmp,'leanchecker','--from-export',nd).strip()
    require('Lean default kernel accepts' in first and digest(nd)==before,'leanchecker')
    second=run(tmp,'lean4lean','-v','--import',nd)
    checked={s.split()[2] for s in second.splitlines() if s.startswith('adding thmDecl ')}
    require(digest(nd)==before and set(names)<=checked,'lean4lean inventory')
    return dict(leanchecker=first,lean4lean=second.splitlines()[-1],requested=len(names),raw=before)
def precompile(tmp,spec):
    inputs()
    for path in FILES:
        if not spec and path==FILES[-1]:continue
        shutil.copyfile(PRE/'request'/path.name if spec else path,tmp/path.name)
        compile_file(tmp,path.stem)
def proof(tmp):
    r=inputs()
    source=SRC/'Meaning.lean'
    shutil.copyfile(source,tmp/source.name)
    compile_file(tmp,'Meaning')
    names=['WindowBridge.Meaning.'+n for n in re.findall(r'^theorem (\w+)',source.read_text(),re.M)]
    (tmp/'Audit.lean').write_text('import Meaning\n'+'\n'.join('#print axioms '+n for n in names)+'\n')
    audit=run(tmp,'lean','Audit.lean')
    require(len(audit.splitlines())==len(names),'name count')
    for name,line in zip(names,audit.splitlines()):
        require("'"+name+"'" in line and ('does not depend on any axioms' in line or set(line.split('[')[-1].strip(']').split(', '))<={'propext','Classical.choice','Quot.sound'}),line)
    nd=tmp/'Meaning.ndjson'
    with nd.open('wb') as out:run(tmp,'leanexport','Meaning','--',*names,output=out)
    checks=check_export(tmp,nd,names)
    print('Rules',len(names),checks,flush=True)
    return dict(sha=digest(source),audit=audit.splitlines(),checks=checks)
def example(tmp,key,raw):
    r=inputs();names=[t['name'] for t in r['targets'] if t['kind']=='thm' and not (key=='omitted' and t['name']==TARGET)]
    src=tmp/'WindowBridge.lean'
    src.write_text(rewrite(FILES[-1].read_text(),key))
    compile_file(tmp,'WindowBridge')
    out=raw/(key+'.ndjson')
    emit(tmp,names,out)
    observation=compare(out,REQ,PIN)
    before=observation['observed']
    hits=[[q['name'],q['state']] for q in observation['report']['rows'] if q['state']!='match']
    print('Case',key,'scope',hits,'export',before['raw'],flush=True)
    if key in read(PRIOR/'results.json')['cases']:require(before==read(PRIOR/'results.json')['cases'][key]['observed'],'historic case drift')
    if key=='circular':require(before['raw']==read(PRIOR/'holdout.json')['export'],'circular drift')
    chk=check_export(tmp,out,names)
    require(chk['raw']==before['raw'] and not observation['report']['extra'] and observation['report']['leanMatches'],'wrong replay')
    print('Case',key,chk['lean4lean'],flush=True)
    return dict(source=digest(src),observed=before,bytes=out.stat().st_size,leanchecker=chk['leanchecker'],
        lean4lean=chk['lean4lean'],differences=hits,matched=observation['report']['matches'])

VISIBLE=('original','newProof','weaker','omitted','premise','definition','reverseGuard','scale','decimal','plane','echo')
SPEC={
 'original':{},'newProof':{},'weaker':{TARGET:'WithBound'},'omitted':{TARGET:'absent'},
 'premise':{TARGET:'WithTrue'},'definition':{FUNCTION:'AddedZero'},'circular':{TARGET:'WithAnswer'},
 'reverseGuard':{TARGET:'WithDenial'},'scale':{TARGET:'WithScale'},'decimal':{TARGET:'WithDecimal'},
 'plane':{FUNCTION:'OnPlane'},'composed':{FUNCTION:'AddedZero',TARGET:'WithScale'},
 'echo':{TARGET:'WithAnswer'},'unknown':{TARGET:'unreviewed'}}

def rulebook(tmp,rules):
    out=run(tmp,'node',SRC/'rulebook.cjs',tmp/'Meaning.ndjson',PIN)
    book=json.loads(out)
    require(book['export']==rules['checks']['raw']==digest(tmp/'Meaning.ndjson'),'Unchecked rule data')
    require(rules['sha']==digest(SRC/'Meaning.lean'),'Different source')
    return dict(pin=PIN,source=rules['sha'],checks=rules['checks'],book=book)
def saved(p,doc):
    b=(json.dumps(doc,ensure_ascii=False,indent=2)+'\n').encode()
    if p.exists():require(p.read_bytes()==b,'Changed: '+str(p))
    else:
        with p.open('xb') as f:f.write(b)
def combine(spec,control,reports):
    r=inputs()
    lib=rulebook(spec,control)
    tests={}
    for key in cases:
        info=reports[key]
        a=info['observed']
        require(a['lean']==lib['book']['lean'] and a['axioms']==r['allowedAxioms'],'environment')
        require(len(a['rows'])==len(r['targets'])==79,'count')
        require(info['source']==hashlib.sha256(rewrite(FILES[-1].read_text(),key).encode()).hexdigest(),'source link')
        require(a['raw'] and info['leanchecker'].startswith('Lean default kernel accepts') and 'checked' in info['lean4lean'],'audit')
        hits={}
        for row,goal in zip(a['rows'],r['targets']):
            require(row['name']==goal['name'],'target')
            if row['kind']=='absent':hits[row['name']]='absent';continue
            require(row['kind']==goal['kind'],'kind')
            if row['digest']!=goal['digest']:
                hits[row['name']]=next((n for n,v in lib['book']['rules'].items() if v==row['digest']),'unreviewed')
        require(hits==SPEC[key],'wrong changed shapes '+str((key,hits)))
        require(info['matched']==(not hits),'structural status')
        tests[key]=dict(shapes=hits,export=a['raw'],bytes=info['bytes'],input=info['source'],
                checker=info['leanchecker'],other=info['lean4lean'])
    require(len({t['export'] for t in tests.values()})==len(tests),'duplicate examples')
    require(tests['circular']['export']==read(PRIOR/'holdout.json')['export'],'old holdout')
    saved(SRC/'rules.json',lib)
    saved(SRC/'exhibits.json',{k:reports[k] for k in VISIBLE})
    saved(H/'observations.json',dict(request=PIN,ruleProof=control,cases=tests))
    print('PASS',len(tests),'two-checker exports and',len(control['audit']),'named rules. All fingerprints bound to the frozen request.')
def main():
    import argparse
    cli=argparse.ArgumentParser()
    cli.add_argument('--retain',type=Path,help='Optional NEW directory for local raw exports, approximately 1.3 GB.')
    opt=cli.parse_args()
    with tempfile.TemporaryDirectory(prefix='cw-meaning-') as td:
        s=Path(td);spec=s/'spec';ans=s/'answers'
        raw=opt.retain.resolve() if opt.retain else s/'raw'
        for directory in [raw,spec,ans]:directory.mkdir(exist_ok=False)
        precompile(spec,True)
        precompile(ans,False)
        control=proof(spec)
        pre=rulebook(spec,control)
        require(pre['pin']==PIN,'request')
        reports={k:example(ans,k,raw) for k in cases}
        combine(spec,control,reports)
        run(ans,'node',H/'test.cjs',raw)
        print('PASS structural and meaning decisions including the unseen files.')
if __name__=='__main__':main()
