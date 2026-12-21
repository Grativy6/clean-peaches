"""Reproduce the two distinct requests, compare the raw results and check the status codes."""
from pathlib import Path
import json,subprocess,sys,tempfile,hashlib
H=Path(__file__).resolve().parent
W=H.parents[1]/'work/claim-window-tolerance'
def test(write=False):
    def run(*args,code=0):
        r=subprocess.run(['node',W/'reader.cjs',*args],cwd=W,capture_output=True,timeout=30)
        if r.returncode!=code:raise RuntimeError((args,r.returncode,r.stderr.decode()))
        return r.stdout,r.stderr.strip().decode()
    def check(condition,msg):
        if not condition:raise RuntimeError(msg)
    def result(p,raw):
        file=H/p.name
        if write and not file.exists():file.open('xb').write(raw)
        check(file.read_bytes()==raw,p.name)
        p.write_bytes(raw)
    def fp(b):return hashlib.sha256(b).hexdigest()
    raw=lambda data:json.dumps(data,sort_keys=True,separators=(',',':')).encode()
    with tempfile.TemporaryDirectory(prefix='window-example-') as td:
        tmp=Path(td)
        row=tmp/'observations.json'
        result(row,raw([dict(x='4',y='0',center='0',radius='0.01')]))
        for model,x,code,price in [('plane','3',0,'1/40'),('line','3',2,'41/900'),('band','3',2,'41/900'),('line','4',2,None)]:
            name='away' if x=='4' else model
            draft=tmp/(name+'.draft.json')
            o=dict(model=model,x=x,y='1',delta='0.04',purpose='Check the centre at one input.',previous=None)
            if model!='plane':o.update(eta='0.01')
            result(draft,raw(o))
            q,stamp=run('freeze',draft)
            check(fp(q)==stamp,'request digest')
            saved=tmp/(name+'.request.json');result(saved,q);result(saved.with_suffix('.sha256'),(stamp+'\n').encode())
            body,pin=run('read',saved,stamp,row,code=code)
            check(fp(body)==pin,'comparison digest')
            comparison=tmp/(name+'.receipt.json');result(comparison,body)
            result(comparison.with_suffix('.sha256'),(pin+'\n').encode())
            v,_=run('verify',saved,stamp,comparison,pin,code=code)
            data=json.loads(v)['result']
            check(data['price']==price and data==json.loads(body)['result'],name)
            print(name,data['status'],data['interval'],stamp,pin)
        run('verify',tmp/'line.request.json',(tmp/'line.request.sha256').read_text().strip(),tmp/'band.receipt.json',(tmp/'band.receipt.sha256').read_text().strip(),code=1)
        print('PASS different commitments with identical numerical intervals cannot substitute for one another.')
if __name__=='__main__':test(sys.argv[1:]==['--write'])
