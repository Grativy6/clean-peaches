"""Additional adversarial controls from Room A, using exactly the same generator."""
from recheck import *
BUILT={'CircleDegree':'626844b23485fe62fa6c5509159f66082300bd24f4c73b9ab02f599887e20bba',
'CircleSharp':'a9aed4fcb51fcb7be8ed7f7bd462a7af2ad147248faade033b1e5d1e20167b17',
'Seventh':'cda386d058c57eaeef35f93227646ee32f236c31153e8abd6e1a665451913114',
'Ninth':'319aa47d42dedcb972576b3a452349f60e257886490f95e27dac05b4f0d6fe0f'}
def task(tmp):
    prepare(tmp)
    for name,pin in BUILT.items():
        src=A/(name+'.lean')
        require(digest(src)==pin,'Extra theorem drift '+name)
        shutil.copyfile(src,tmp/src.name);compile_file(tmp,name)
        print('Compiled',name,flush=True)
    run(tmp,'node',WORK/'more.cjs',tmp)
    additional=['WindowBridge.Example'+s+'.'+t for s,vals in [('35',['seven_rule','seventh_reading']),('38',['nine_rule','ninth_reading'])] for t in ['exact_error','degree_proof']+vals]
    info=audit(tmp,'More',read(tmp/'jobs.json'),additional)
    info.update(additional=BUILT,appendix=digest(WORK/'AliasProof.lean'),maker=digest(WORK/'more.cjs'))
    saved(H/'extra.json',info)
    saved(WORK/'more.json',dict(replay=info['proofs'],records=info['terms']['records'],compiled=info['source']))
    print('PASS all six extra jobs, plus the bound degree certificates and seven/nine readings.')
if __name__=='__main__':
    with tempfile.TemporaryDirectory(prefix='more-') as d:task(Path(d))
