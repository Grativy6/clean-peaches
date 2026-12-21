"""Check refusal to substitute an unrelated formula, then break one valid Lean conclusion."""
from pathlib import Path
import tempfile,subprocess,hashlib,json
from certify import T,H,ensure,load_checked,covered,generate,compile_file
def check(root):
    def inputs(k):
        paths=(T/'band.request.json',T/'band.receipt.json',H/('band-'+k+'.json'))
        return [(p,p.with_suffix('.sha256').read_text().strip()) for p in paths]
    data=inputs('justEnough')
    def no(name,request):
        tmp=root/name;tmp.mkdir()
        try:load_checked(tmp,request)
        except (ValueError,RuntimeError) as exc:
            print('Rejected',name,str(exc)[:130])
            return
        raise RuntimeError('accepted '+name)
    no('wrong-pin',data[:2]+[(data[2][0],inputs('hiddenGap')[2][1])])
    f=json.loads(data[2][0].read_bytes())
    f['atTarget']=False
    b=(json.dumps(f,sort_keys=True,ensure_ascii=False,indent=2)+'\n').encode()
    edited=root/'changed.json';edited.write_bytes(b)
    no('forged-target',data[:2]+[(edited,hashlib.sha256(b).hexdigest())])
    no('wrong-circle',data[:2]+[(H/'line-hidden.json',(H/'line-hidden.sha256').read_text().strip())])
    j,r,t=load_checked(root,data)
    body=generate.build(j,r,t)
    msg='theorem target : |u !₂[(3),(1),(1)]| ≤ (1 / 25) := by'
    ensure(body.count(msg)==1,'target text')
    # Error = 1/1000, so the same proof must not certify the limit 1/1001.
    bad=body.replace(msg,msg.replace('1 / 25','1 / 1001'))
    (root/'Positive.lean').write_text(body)
    (root/'Negative.lean').write_text(bad)
    compile_file(root,'Positive')
    print('Accepted unchanged target and evidence')
    try:compile_file(root,'Negative')
    except RuntimeError as exc:
        ensure('unsolved goals' in str(exc) or 'False' in str(exc),'unexpected failure '+str(exc))
        print('Lean rejected the changed tolerance at the same target.',str(exc)[:170])
        return
    raise RuntimeError('changed tolerance accepted')
if __name__=='__main__':
    with tempfile.TemporaryDirectory(prefix='two-limits-') as td:
        root=Path(td);covered(root);check(root)
