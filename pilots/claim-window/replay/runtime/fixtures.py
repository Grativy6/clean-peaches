"""Keep small reproducible cases. Never store a personal request here."""
from verify_words import W,HERE as H,Q,inspect,require,digest,load
import subprocess,sys,tempfile
def obtain(root,d,name):
    q=Q/(d+'.request.json');key=q.with_suffix('.sha256').read_text().strip()
    require(digest(q.read_bytes())==key,'exercise')
    args=[str(q),key,'@'+name]
    def run(*a):
        return subprocess.run(['node',W/'run.cjs',*a],capture_output=True,timeout=45)
    r=run('run',*args)
    require(r.returncode in (0,2,3),r.stderr.decode())
    k=r.stderr.decode().splitlines()[0]
    require(digest(r.stdout)==k,'run bytes')
    p=root/(d+'-'+name+'.json')
    p.write_bytes(r.stdout)
    item=load(r.stdout);state=inspect(item,load(q.read_bytes()),key)
    require(r.returncode=={'covered':0,'counterexample':2,'observed':3}[state],'exit')
    second=run('verify',*args,str(p),k)
    require(second.returncode==r.returncode and second.stderr==r.stderr,'fresh replay')
    return item,k
def examples():
    out={}
    with tempfile.TemporaryDirectory(prefix='run-records-') as d:
        root=__import__('pathlib').Path(d)
        for model in ['circle','plane','space']:
            for name in ['half','sign','circle','pal']:
                s,k=obtain(root,model,name)
                key=model+'-'+name
                out[key]=s
                print(key,s['status'],s['totals']['agree'],'of',s['totals']['considered'],k,flush=True)
                if model=='circle' or key=='plane-half':
                    for f,b in [(H/(key+'.json'),(root/(key+'.json')).read_bytes()),(H/(key+'.sha256'),(k+'\n').encode())]:
                        if f.exists():require(b==f.read_bytes(),'file changed '+key)
                        else:
                            with f.open('xb') as g:g.write(b)
    return out
if __name__=='__main__':examples()
