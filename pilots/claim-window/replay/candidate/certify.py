"""Check actual retained receipt bytes and regenerate a local Lean file from a data-only grammar."""
import argparse,sys,re,tempfile,json,subprocess,hashlib,shutil
from pathlib import Path
from confirm import verify,ensure
from cases import H,W,T,run as node
from replay_chart import pre,compile_file,digest,saved,check
from run import check_export,run
import generate

def covered(root):
    pre(root)
    src=W/'Candidate.lean'
    data=json.loads((W/'chart.json').read_bytes())
    ensure(data['source']==digest(src),'source digest')
    for f,pin in data['imports'].items():ensure(digest(root/f)==pin,f)
    shutil.copyfile(src,root/src.name)
    compile_file(root,'Candidate')

def load_checked(root,items):
    args=[]
    for i,(path,key) in enumerate(items):
        path=Path(path)
        ensure(path.is_file() and path.stat().st_size<=800000,'choose a small JSON file')
        b=path.read_bytes()
        ensure(hashlib.sha256(b).hexdigest()==key,'retained fingerprint mismatch')
        saved_path=root/f'input{i}.json'
        saved_path.write_bytes(b);args.extend([saved_path,key])
    rc=node('verify',*args)
    ensure(rc.stdout==args[4].read_bytes(),'candidate regeneration mismatch')
    comp=json.loads(args[2].read_bytes())
    j=json.loads(rc.stdout)
    ensure(comp['spec']==json.loads(args[0].read_bytes()),'request mismatch')
    verify(dict(job=j,spec=comp['spec'],comparison=comp['result']))
    return j,comp['spec'],comp['result']

def save_once(p,b):
    if p.exists():ensure(p.read_bytes()==b,p.name+' differs')
    else:
        with p.open('xb') as dst:dst.write(b)

def personal(tmp,items,save):
    j,r,t=load_checked(tmp,items)
    body=generate.build(j,r,t)
    print('Recomputed the request, comparison and candidate. The independent arithmetic agrees.',flush=True)
    covered(tmp)
    src=tmp/'Personal.lean'
    src.write_text(body)
    compile_file(tmp,'Personal')
    evidence=check(tmp,'Personal','WindowBridge.Selected')
    evidence.update(inputs=[key for path,key in items],targetWithin=j['atTarget'],assumptions=j['admissible'],rule=j['rule'])
    if save:
        save=Path(save)
        ensure(save.is_dir(),'Use an existing folder for the two evidence files.')
        save_once(save/'Personal.lean',src.read_bytes())
        saved(save/'Personal.json',evidence)
    print('Selected.target within?',j['atTarget'],'Selected.evidence',j['admissible'],flush=True)
    return 0 if j['atTarget'] and j['admissible']=='holds' else 2

def many(tmp,source,names):
    ensure(names and len(set(names))==len(names),'inventory')
    (tmp/'Typed.lean').write_text(source)
    compile_file(tmp,'Typed')
    (tmp/'Audit.lean').write_text('import Typed\n'+''.join('#print axioms '+n+'\n' for n in names))
    ax=run(tmp,'lean','Audit.lean').splitlines()
    ensure(len(names)==len(ax),'missing axiom report')
    for n,s in zip(names,ax):
        ensure(s.startswith("'"+n+"' ") and ('does not depend on any axioms' in s or
            ('depends on axioms: [' in s and set(s.split('[')[-1].strip(']').split(', '))<=
             {'propext','Classical.choice','Quot.sound'})),s)
    nd=tmp/'Typed.ndjson'
    with nd.open('wb') as out:run(tmp,'leanexport','Typed','--',*names,output=out)
    replay=check_export(tmp,nd,names)
    print(replay,flush=True)
    return dict(source=digest(tmp/'Typed.lean'),names=names,axioms=ax,replay=replay)

def bundle(tmp):
    result=[]
    for name in ['band-justEnough','band-hiddenGap','band-maximum','line-hidden','band-hidden','plane-hiddenDegree','plane-onplane','plane-source']:
        f=name.split('-')[0]
        paths=[T/(f+'.request.json'),T/(f+'.receipt.json'),H/(name+'.json')]
        keys=[p.with_suffix('.sha256').read_text().strip() for p in paths]
        box=tmp/name
        box.mkdir()
        result.append((name,*load_checked(box,list(zip(paths,keys)))))
    for i,t in enumerate(json.loads(subprocess.check_output(['node',H/'controls.cjs'],timeout=30))):
        verify(t)
        result.append(('control-'+str(i),t['job'],t['spec'],t['comparison']))
    ensure(len(result)==20,'batch inventory')
    rows=[];names=[];parts=[]
    for i,(description,j,r,t) in enumerate(result):
        n='Selected'+str(i)
        src=generate.build(j,r,t,n)
        parts.append(src if i==0 else src.split('noncomputable section\n')[1])
        names.extend('WindowBridge.'+n+'.'+k for k in re.findall(r'^theorem (\w+)',src,re.M))
        rows.append(dict(name=description,namespace=n,formula=j['formula'],request=j['request'],
                         targetWithin=j['atTarget'],assumptions=j['admissible'],calculation=j['calculation']))
    return '\n'.join(parts),names,rows

def batch(tmp,prepare=True):
    src,names,rows=bundle(tmp)
    if prepare:covered(tmp)
    record=many(tmp,src,names)
    record.update(jobs=rows,rule=digest(W/'Candidate.lean'))
    save_once(H/'Typed.lean',src.encode())
    saved(H/'typed.json',record)
    print(len(rows),'selected candidates',len(names),'named conclusions')
    return 0
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--batch',action='store_true')
    p.add_argument('--output',type=Path)
    p.add_argument('inputs',nargs='*')
    args=p.parse_args()
    with tempfile.TemporaryDirectory(prefix='one-candidate-') as td:
        tmp=Path(td)
        if args.batch:
            ensure(not args.inputs and not args.output,'batch takes no other arguments')
            return batch(tmp)
        ensure(len(args.inputs)==6,'Supply the request, comparison and formula check, each followed by its fingerprint.')
        return personal(tmp,list(zip(args.inputs[::2],args.inputs[1::2])),args.output)
if __name__=='__main__':
    try:sys.exit(main())
    except Exception as exc:
        print('No verified result.',str(exc),file=sys.stderr)
        sys.exit(1)
