"""Replay the PAL handoff and controlled submissions against an already saved request.
Run only these known sources, in a fresh build directory. No downloaded answer code.
"""
from pathlib import Path
import tempfile, subprocess, hashlib, json, os, sys, shutil
HERE=Path(__file__).resolve().parent
BASE=HERE.parents[1]
PRE=BASE/'work'/'claim-window-requests'
sys.path.insert(0,str(PRE))
from prepare import compile_file,run,emit
DESK=BASE/'work'/'claim-window'
PAL=DESK/'PAL-Workshop-0.1.0'/'proofs'
RING=BASE/'work'/'lean-peaches-orchard'/'examples'/'collision-ring'
FILES=[PAL/'Front.lean',PAL/'Projection.lean',PAL/'Still.lean',RING/'CollisionRing.lean',DESK/'WindowBridge.lean']
def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def require(ok,what):
    if not ok:raise RuntimeError(what)
def compare(src,request,pin):
    c=subprocess.run(['node',PRE/'guard.cjs','check',src,request,pin],capture_output=True,timeout=90)
    require(c.returncode in [0,2],c.stderr.decode()[-950:])
    check=json.loads(c.stdout)
    require(check['observed']['raw']==digest(src) and check['request']==pin,'Binding mismatch')
    require(check['report']['matches']==(c.returncode==0),'Inconsistent status')
    return check
def generate(work,keep=None):
    req=PRE/'PAL-v2.request.json'
    pin=(HERE/'kept-before-v2.sha256').read_text().split()[0]
    require(digest(req)==pin,'Pre-work copy did not match the separately held fingerprint')
    targets=json.loads(req.read_bytes())['targets']
    names=[t['name'] for t in targets if t['kind']=='thm']
    leaf='WindowBridge.discarded_distance'
    prior=json.loads((HERE.parent/'two-checkers'/'observations.json').read_bytes())
    log=HERE.parent/'claim-window'/'lean.log'
    require(digest(log)==prior['baseline_receipt'],'Unexpected prior handoff')
    for src in FILES:
        require(src.name+' '+digest(src) in log.read_text(encoding='utf8'),src.name)
        shutil.copyfile(src,work/src.name)
        if src!=FILES[-1]:compile_file(work,src.stem)
    edits={
      'original':None,
      'weaker':('dist other blueOut ^ 2=81/8','dist other blueOut ^ 2≤11'),
      'omitted':None,
      'newProof':('^ 2=81/8 := by','^ 2=81/8 := by\n  apply Eq.symm'),
      'premise':('theorem discarded_distance :','theorem discarded_distance (_extra : True) :'),
      'definition':('ℝ := b 0/2','ℝ := b 0/2 + 0')
    }
    results={}
    start=FILES[-1].read_text(encoding='utf8')
    for case,edit in edits.items():
        src=work/'WindowBridge.lean'
        if edit:require(start.count(edit[0])==1,'Unexpected starting point')
        src.write_text(start.replace(*edit) if edit else start,encoding='utf8')
        compile_file(work,'WindowBridge')
        nd=work/'Bridge.ndjson'
        emit(work,[n for n in names if n!=leaf or case!='omitted'],nd)
        if keep:
            shutil.copyfile(nd,keep/(case+'.ndjson'))
        check=compare(nd,req,pin)
        obs=check['observed']
        failed=[[r['name'],r['state']] for r in check['report']['rows'] if r['state']!='match']
        print(case,nd.stat().st_size,obs['raw'],failed,flush=True,file=sys.stderr)
        expected={'weaker':[[leaf,'changed']],'omitted':[[leaf,'missing']],'premise':[[leaf,'changed']],
                  'definition':[['WindowBridge.lastX','changed']]}.get(case,[])
        require(failed==expected and check['report']['matches']==(not expected),'Unexpected comparison')
        if case in prior['cases']:require(obs['raw']==prior['cases'][case]['export_sha256'],'Historic file drift')
        if case=='newProof':require(obs['raw']!=results['original']['observed']['raw'],'No proof change')
        first=run(work,'leanchecker','--from-export',nd).strip()
        require('Lean default kernel accepts' in first and digest(nd)==obs['raw'],'First replay')
        second=run(work,'lean4lean','-v','--import',nd)
        checked={s.split()[2] for s in second.splitlines() if s.startswith('adding thmDecl ')}
        require([r['name'] for r in obs['rows'] if r['kind']=='thm']==[n for n in names if n in checked],'Second inventory')
        require(digest(nd)==obs['raw'] and digest(req)==pin,'Changed during replay')
        print('Both accepted',case,file=sys.stderr,flush=True)
        results[case]={'source':digest(src),'observed':obs,'bytes':nd.stat().st_size,'leanchecker':first,
                       'lean4lean':second.splitlines()[-1],'differences':failed,'matched':check['report']['matches']}
    return {'kept':pin,'lean':run(work,'lean','--version').strip(),
            'tools':{t:digest(Path(shutil.which(t))) for t in ('lean','leanexport','leanchecker','lean4lean')},'cases':results}
if __name__=='__main__':
    with tempfile.TemporaryDirectory(prefix='pre-claim-') as td:
        print(json.dumps(generate(Path(td)),ensure_ascii=False,indent=2))
