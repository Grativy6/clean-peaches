"""Make synthetic cases. Recompute all six inputs to the recipient instructions."""
from pathlib import Path
import json,sys,subprocess
from hashlib import sha256
from tempfile import TemporaryDirectory
from confirm import verify,ensure
H=Path(__file__).resolve().parent
W=H.parents[1]/'work/claim-window-candidate'
T=H.parent/'tolerance'
def run(*xs):
    p=subprocess.run(['node',W/'inspect.cjs',*xs],capture_output=True,timeout=20)
    ensure(p.returncode in (0,2),p.stderr[-250:])
    return p
def freeze(p,b,write):
    if write and not p.exists():p.open('xb').write(b)
    ensure(p.read_bytes()==b,p.name)
def examples(write=False):
    data=json.loads(subprocess.check_output(['node','-e',
       "console.log(JSON.stringify(require('./inspect.cjs').candidate.samples))"],cwd=W))
    for demo,spec in [('hiddenGap','band'),('justEnough','band'),('maximum','band'),('hidden','line'),
                      ('hidden','band'),('hiddenDegree','plane'),('onplane','plane'),('source','plane')]:
        base=spec+'-'+demo
        auth=[]
        for key in ('request','receipt'):
            auth.extend((T/(spec+'.'+key+'.json'),(T/(spec+'.'+key+'.sha256')).read_text().strip()))
        with TemporaryDirectory() as td:
            raw=Path(td)/'typed.txt';raw.write_bytes(data[demo].encode())
            v=run('check',*auth,raw)
        calc=H/(base+'.json')
        freeze(calc,v.stdout,write)
        freeze(H/(base+'.sha256'),v.stderr,write)
        ensure(sha256(v.stdout).hexdigest()==v.stderr.decode().strip(),'hash')
        job=json.loads(v.stdout)
        expected=0 if job['atTarget'] and job['admissible']=='holds' else 2
        ensure(expected==v.returncode,'exit')
        verify(dict(job=job,spec=json.loads(auth[0].read_bytes()),comparison=json.loads(auth[2].read_bytes())['result']))
        rc=run('verify',*auth,calc,v.stderr.decode().strip())
        ensure((rc.stdout,rc.stderr,rc.returncode)==(v.stdout,v.stderr,v.returncode),'roundtrip')
        print(base,job['atTarget'],job['admissible'],v.stderr.decode().strip())
if __name__=='__main__':examples(sys.argv[1:]==['--write'])
