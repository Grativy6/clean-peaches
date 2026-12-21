"""Compile the original Rust model and measure the live local process."""
from verify_words import HERE as H,W,digest,require,load,binary,F
import json,subprocess,tempfile,shutil
from pathlib import Path
source=W.parent/'claim-window/PAL-Workshop-0.1.0/src/model.rs'
def run():
    require(digest(source.read_bytes())=='2549c03da68600de26038de9514dc825d2efe75756f823fb2b6690dd510e4a00','PAL model changed')
    direct=load((H/'circle-half.json').read_bytes())['rows'][:12]
    full=load((H/'circle-pal.json').read_bytes())['rows']
    tests=['row '+' '.join(r['input']) for r in direct]+[r['label'] for r in full]
    with tempfile.TemporaryDirectory(prefix='pal-bits-') as td:
        here=Path(td)
        for p in [source,H/'probe.rs']:shutil.copyfile(p,here/p.name)
        before=digest((here/'model.rs').read_bytes());require(before==digest(source.read_bytes()),'source copy')
        subprocess.run(['rustc','--edition=2021','-Dwarnings','-O','probe.rs','-o','probe'],cwd=here,check=True,timeout=75)
        program=here/'probe';pin=digest(program.read_bytes())
        proc=subprocess.run([program],input=('\n'.join(tests)+'\n').encode(),capture_output=True,check=True,timeout=30,cwd=here)
        require(digest(program.read_bytes())==pin,'executable changed')
        rows=[s.split() for s in proc.stdout.decode().splitlines()]
        same=[];mismatch=[];k=0
        for line,r,ident in zip(rows,direct+full,tests,strict=True):
            x,y,z,o=map(binary,line)
            require(F(x)==2*F(o),'native departure '+ident)
            target=r['input']+[r['output']]
            if ident.startswith('row '):require(line==target,'drift stage')
            elif line==target:same.append(ident)
            else:mismatch.append(dict(law=ident,native=line,wasm=target))
            if not ident.startswith('row '):
                a,b,c=map(F,[x,y,z])
                k+=int(2*a+2*b+c==9 and 2*(a*a+b*b+c*c)==9*a)
        tool=subprocess.check_output(['rustc','-Vv']).decode().strip()
        return dict(compiler=tool,solver=before,driver=digest((H/'probe.rs').read_bytes()),native=pin,output=digest(proc.stdout),
          directCalls=len(direct),fullCalls=len(full),agreed=len(same),exactCircleCalls=k,differences=mismatch)
if __name__=='__main__':print(json.dumps(run(),indent=2))
