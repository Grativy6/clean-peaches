"""Local replay with Room A and Room B. Trusted sources only."""
from pathlib import Path
import os,sys,re,json,tempfile,shutil
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
SOURCE=ROOT/'work/claim-window-tolerance'
OLD=HERE.parent/'domains'
BUDGET=HERE.parent/'room-b-error-budget'
sys.path.insert(0,str(OLD))
from integration import A,B,digest,inputs,require,read,precompile,compile_file,check_export,saved,run
PINS={
 A/'CircleOnly.lean':'b5cbb07ea582d67f07f43965622c40040691476aa3b046ad4d0432cad70bbf47',
 A/'QuadraticBudget.lean':'047c6809ccf428875d9bedd1a61094167d0357a446392bbc4cf347839865ef41',
 A/'ProbeLimits.lean':'4c908887721b87a5822ef7c9dee57505391fbae0412cbfa9c851060db3c0247b',
 B/'PlaneReceipt.lean':'33142d9cec5600ded63d7264ace24934c12c27939757c11f2d1507223dec0a54',
 BUDGET/'ReadingBounds.lean':'77a2e90659a666455f1f953756e65afb9b7ec3159bac9093b7d31bdd25df5fba',
 BUDGET/'Cheapest.lean':'ea753948d06c17d3a07908fa6956a0dad191e8527b0d4ebbe5605eabeeb9fca1',
 BUDGET/'SignedCost.lean':'fe55c8358a5f7f6d629c6e49d306f5bf116e12b77a0d7bb13f0a69f78bf078b8',
 BUDGET/'SupportingRow.lean':'c75299ce2af362864c02e84fa4ff6c21fdf10711fe574f0627fa07a0801ebba3',
 BUDGET/'ErrorBudget.lean':'27b48d86d0db7573afe36217cf4cb76dceefde6c22f85304e6aa417449a8b095'}
def prepare(tmp):
    inputs();precompile(tmp,True)
    for source,pin in PINS.items():
        require(digest(source)==pin,'Dependency '+source.name)
        shutil.copyfile(source,tmp/source.name)
        compile_file(tmp,source.stem)
        print('Compiled',source.name,flush=True)
def compile_extra(tmp,fn):
    shutil.copyfile(SOURCE/fn,tmp/fn)
    compile_file(tmp,Path(fn).stem)
    print('Compiled',fn,digest(tmp/fn),flush=True)
def check(tmp,filename,ns):
    names=[ns+'.'+s for s in re.findall(r'^theorem (\w+)',(tmp/(filename+'.lean')).read_text(),re.M)]
    require(len(names)>0 and len(names)==len(set(names)),'Theorem count')
    (tmp/'Audit.lean').write_text('import '+filename+'\n'+''.join('#print axioms '+n+'\n' for n in names))
    checks=run(tmp,'lean','Audit.lean').splitlines()
    require(len(checks)==len(names),'Axiom count')
    for name,line in zip(names,checks):
        require(line.startswith("'"+name+"' ") and ('does not depend on any axioms' in line or
            ('depends on axioms: [' in line and set(line.split('[')[-1].strip(']').split(', '))<=
             {'propext','Classical.choice','Quot.sound'})),line)
    nd=tmp/(filename+'.ndjson')
    with nd.open('wb') as out:run(tmp,'leanexport',filename,'--',*names,output=out)
    r=check_export(tmp,nd,names)
    print(r,flush=True)
    return dict(names=names,axioms=checks,replay=r,source=digest(tmp/(filename+'.lean')))
if __name__=='__main__':
    with tempfile.TemporaryDirectory(prefix='pal-tolerance-') as td:
        tmp=Path(td);prepare(tmp)
        compile_extra(tmp,'Tolerance.lean')
        report=check(tmp,'Tolerance','WindowBridge.Tolerance')
        report['imports']={p.name:sh for p,sh in PINS.items()}
        saved(SOURCE/'rule.json',report)
