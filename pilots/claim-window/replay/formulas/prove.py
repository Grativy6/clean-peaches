"""Fresh proof of one specific request. Never pass downloaded source text to Lean."""
from recheck import *
from independent import verify_source
import argparse
def job_inputs(root,request,pin,task,key):
    # Snapshot once before calling the reader. Only submitted data is untrusted.
    import hashlib
    for f,saved_name,fingerprint in [(request,'ask.json',pin),(task,'task.json',key)]:
        require(f.is_file() and f.stat().st_size<220000,'small JSON required')
        b=f.read_bytes();require(hashlib.sha256(b).hexdigest()==fingerprint,'wrong retained fingerprint')
        (root/saved_name).write_bytes(b)
    run(root,'node',WORK/'task.cjs','prepare',root/'ask.json',pin,root/'task.json',key,root)
    info=read(root/'details.json')
    verify_source(info,(root/'Personal.lean').read_text())
    require((root/'Personal.lean').is_file() and digest(root/'Personal.lean')==read(root/'task.json')['proofSource'],'source drift')
    return info

def check_file(tmp,nd,proof):
    require(nd.is_file() and 0<nd.stat().st_size<=160*1024*1024,'unsupported export size')
    local=tmp/'submission.ndjson'
    shutil.copyfile(nd,local)
    info=read(tmp/'ask.json')
    binding=json.loads(run(tmp,'node',WORK/'submission.cjs',local,tmp/'ask.json',digest(tmp/'ask.json')))
    require(binding['delivery']==digest(local),'wrong file')
    require(binding['transformation']['environmentOK'],'changed ambient definitions or assumptions')
    term=proof['terms']['records'][0]['expression']
    require(term==binding['transformation']['definition'],'The declared lastX expression is different. This certificate cannot travel.')
    return dict(expression=term,file=digest(local),matchingBody=True,domainReport=binding,
                limit='This link compares the formula. It does not replay a third-party submission or clear other obligations.')
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('request',type=Path)
    p.add_argument('request_pin')
    p.add_argument('job',type=Path)
    p.add_argument('job_pin')
    p.add_argument('--submission',type=Path)
    p.add_argument('--save',type=Path)
    args=p.parse_args()
    with tempfile.TemporaryDirectory(prefix='personal-equation-') as td:
        tmp=Path(td)
        detail=job_inputs(tmp,args.request,args.request_pin,args.job,args.job_pin)
        print('Inputs agree under separate parsers. Starting Lean.',flush=True)
        prepare(tmp)
        evidence=audit(tmp,'Personal',read(tmp/'jobs.json'))
        outcome=detail['coverage'][detail['domain']]
        result=dict(schema='claim-window.local-proof/1',request=args.request_pin,task=args.job_pin,
             claim=detail['input'],region=detail['domain'],result=outcome,proof=evidence)
        if args.submission:result['submission']=check_file(tmp,args.submission,evidence)
        if args.save:saved(args.save,result)
        print('VERIFIED',detail['domain'],outcome,'body',evidence['terms']['records'][0]['expression'])
        if args.submission:print('MATCHES EXACT SUBMISSION BODY',result['submission']['file'])
        if outcome['status']!='equal':sys.exit(2)
if __name__=='__main__':main()
