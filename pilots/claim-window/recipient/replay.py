from pathlib import Path
import json,sys,tempfile,subprocess,time,re,shutil
from check import HERE,digest,require

examples=HERE/'example'
keys=['both','target','evidence','neither']
def pair(id):
    file=examples/(id+'.json')
    pin=(examples/(id+'.sha256')).read_text().strip()
    require(digest(file)==pin,'changed sample '+id)
    return file,pin

def check(kit,tmp):
    common=kit/'replay/candidate'
    sys.path.insert(0,str(common))
    import certify,generate
    for module in [certify,generate]:
        require(Path(module.__file__).resolve().is_relative_to(kit),'non-kit module')
    data=json.loads((examples/'exchange.json').read_bytes())
    pins={k:pair(k)[1] for k in data['issued']}
    original=pair('ask-3cm')
    comp=pair('report-3cm')
    jobs=[];programs=[];names=[]
    for idx,key in enumerate(keys):
        row=pair(key)
        args=[original,comp,row]
        step=tmp/key
        step.mkdir()
        j,r,t=certify.load_checked(step,args)
        namespace='Selected'+str(idx)
        source=generate.build(j,r,t,namespace)
        programs.append(source if not idx else source.split('noncomputable section\n')[1])
        names.extend('WindowBridge.'+namespace+'.'+n for n in re.findall(r'^theorem (\w+)',source,re.M))
        expected=data['summary']['outcomes'][key]
        require([j['atTarget'],j['admissible'],j['target']['error']]==expected,key+' result')
        jobs.append(dict(input=key,namespace=namespace,formula=j['formula'],target=j['atTarget'],
                         evidence=j['admissible'],claim=row[1],request=original[1],comparison=comp[1]))
        print('Reproduced',key,*expected,flush=True)
    require(digest(HERE/'comparison.lean.inc')=='04d1f6806219634314b0f2fccd0450bab2dd6cb2f8ca67557e5f7950b0082455','changed proof supplement')
    extra=(HERE/'comparison.lean.inc').read_text()
    names.extend('WindowBridge.Recipient.'+n for n in re.findall(r'^theorem (\w+)',extra,re.M))
    full='\n'.join(programs+[extra])
    require(len(set(names))==len(names),'duplicate proof')
    for token in ['Demonstration only','Reviewer A','Room A teaching case']:
        require(token not in full,'personal text entered proof')
    certify.covered(tmp)
    proof=certify.many(tmp,full,names)
    require(proof['source']==digest(tmp/'Typed.lean'),'source binding')
    require(pins=={k:pair(k)[1] for k in data['issued']},'file changed during replay')
    previous=json.loads((HERE/'verification.json').read_bytes())
    require(previous['inputs']==pins and previous['jobs']==jobs,'changed job or input')
    require((HERE/'Four.lean').read_bytes()==full.encode(),'regenerated proof differs')
    require(proof==previous['proof'],'mathematical replay differs')
    print('PASS',len(names),'named proofs with both checkers')

if __name__=='__main__':
    with tempfile.TemporaryDirectory(prefix='four-replies-') as tmp:
        check(HERE.parent,Path(tmp))
