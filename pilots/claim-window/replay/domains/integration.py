"""Integrate only local pinned Lean sources. Never compile a submission from a user."""
from pathlib import Path
import os,sys,json,shutil,hashlib,subprocess,tempfile,re
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
SRC=ROOT/'work/claim-window-domains'
M=ROOT/'work/claim-window-meaning'
P=ROOT/'work/claim-window-requests'
H=ROOT/'replay/meaning'
A=HERE.parent/'room-a'
B=HERE.parent/'room-b'
sys.path.insert(0,str(H))
from replay import inputs,compile_file,run,require,read,digest,precompile,check_export,FILES,compare,REQ,PIN,emit,saved
# A and B are collaborators on the board. Pin the exact inputs for this build.
SOURCES={M/'Meaning.lean':'9b0c74ab276d9d3742ec7770ce331e6c8f6d1dadedfac6efa32e0ef30d29f85b',
         A/'CircleOnly.lean':'b5cbb07ea582d67f07f43965622c40040691476aa3b046ad4d0432cad70bbf47',
         B/'DomainHandoff.lean':'c3044db363b4349ba4baca77beadfc8bbeb6a56a07c667500a555f934591c8d5'}
def deps(tmp):
    inputs()
    precompile(tmp,True)
    for f,d in SOURCES.items():
        require(digest(f)==d,'Source changed '+str(f))
        shutil.copyfile(f,tmp/f.name)
        compile_file(tmp,f.stem)
        print('Dependency',f.name,d,flush=True)
def check_main(tmp):
    file=SRC/'Domains.lean'
    shutil.copyfile(file,tmp/file.name)
    compile_file(tmp,'Domains')
    print('Compiled Domains',digest(file),flush=True)

def names_of(f,namespace):
    return [namespace+'.'+key for key in re.findall(r'^theorem (\w+)',f.read_text(),re.M)]
def proof(tmp):
    deps(tmp);check_main(tmp)
    groups=[('WindowBridge.Domains',SRC/'Domains.lean'),('WindowBridge.RoomA',A/'CircleOnly.lean'),('ClaimWindow.Handoff',B/'DomainHandoff.lean')]
    names=[n for ns,f in groups for n in names_of(f,ns)]
    require(len(names)==len(set(names)),'names')
    (tmp/'Audit.lean').write_text('import Domains\n'+''.join('#print axioms '+n+'\n' for n in names))
    lines=run(tmp,'lean','Audit.lean').splitlines()
    require(len(lines)==len(names),'axiom line count')
    for name,line in zip(names,lines):
        require(line.startswith("'"+name+"' ") and ('does not depend on any axioms' in line or
            ('depends on axioms: [' in line and set(line.split('[')[-1].strip(']').split(', '))<={'propext','Classical.choice','Quot.sound'})),line)
    nd=tmp/'Domains.ndjson'
    with nd.open('wb') as out:run(tmp,'leanexport','Domains','--',*names,output=out)
    checks=check_export(tmp,nd,names)
    print('Integrated replay',checks,flush=True)
    binding=json.loads(run(tmp,'node',SRC/'shapes.cjs',nd))
    require(binding['export']==checks['raw'] and binding['base']==PIN,'binding')
    return dict(sources={f.name:digest(f) for f in [*SOURCES,SRC/'Domains.lean']},names=names,axioms=lines,
                proofs=checks,terms=binding,counts={ns:len(names_of(path,ns)) for ns,path in groups})
def submission(tmp):
    precompile(tmp,False)
    start=FILES[-1].read_text()
    def once(u,v):
        nonlocal start
        require(start.count(u)==1,u)
        start=start.replace(u,v)
    once('ℝ := b 0/2','ℝ := b 0/2 + (2*((b 0)^2+(b 1)^2+(b 2)^2) - b 0*(2*b 0+2*b 1+b 2))')
    once('(by unfold lastX;ring)','(by unfold lastX; rw [s, e]; ring)')
    src=tmp/'WindowBridge.lean';src.write_text(start)
    reference=read(A/'results.json')
    require(digest(src)==reference['submission']['source'],'different Room A delivery')
    compile_file(tmp,'WindowBridge')
    out=tmp/'circle.ndjson'
    names=[t['name'] for t in inputs()['targets'] if t['kind']=='thm']
    emit(tmp,names,out)
    obs=compare(out,REQ,PIN)
    checks=check_export(tmp,out,names)
    require(checks==reference['submission']['checks'],'Room A export mismatch')
    diffs=[r for r in obs['report']['rows'] if r['state']!='match']
    require(diffs==[reference['comparison']['change']] and obs['observed']['raw']==checks['raw'],'unplanned edits')
    print('Room A submission reproduced',checks,flush=True)
    return dict(source=digest(src),observed=obs['observed'],bytes=out.stat().st_size,
        leanchecker=checks['leanchecker'],lean4lean=checks['lean4lean'],matched=False,differences=[['WindowBridge.lastX','changed']])
if __name__=='__main__':
    which=sys.argv[1] if len(sys.argv)>1 else 'all'
    require(which in ['all','proof','submission'],'expected all, proof or submission')
    with tempfile.TemporaryDirectory(prefix='pal-domain-check-') as folder:
        root=Path(folder)
        if which!='submission':
            tmp=root/'ask';tmp.mkdir()
            saved(SRC/'certificates.json',proof(tmp))
        if which!='proof':
            tmp=root/'answer';tmp.mkdir()
            saved(SRC/'circle.json',submission(tmp))
            if len(sys.argv)>2:
                path=Path(sys.argv[2]).resolve()
                with path.open('xb') as f, (tmp/'circle.ndjson').open('rb') as g:shutil.copyfileobj(g,f)
        if which=='all':
            require(read(SRC/'certificates.json')['terms']['expressions']['WindowBridge.RoomA.CircleOnly']==
                next(r['digest'] for r in read(SRC/'circle.json')['observed']['rows'] if r['name']=='WindowBridge.lastX'),'formula mismatch')
