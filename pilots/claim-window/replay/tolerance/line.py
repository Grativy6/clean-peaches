"""Check the smaller receipt over Room A's uniform circle result."""
from pathlib import Path
import shutil,tempfile
from run import HERE,SOURCE,PINS,inputs,precompile,require,digest,compile_file,compile_extra,check,saved
AREA=HERE.parent/'room-a-circle-tolerance'
FILES={p:h for p,h in PINS.items() if p.name in ('CircleOnly.lean','QuadraticBudget.lean','ProbeLimits.lean')}
FILES.update({
 AREA/'CircleBand.lean':'6f13d35f2359f5addc791b89c6e8b2a048525cc6841eee1fb9a8aede473d58b7',
 AREA/'ChordInterval.lean':'9a88badecd25299e2c6a5e1fd8ee1007d87d8863b47610b3f838156aaeaaeb02',
 AREA/'Centimetres.lean':'74f8766618a9ce6f90cd8fcf6abd91124fc42a65caad471b03080f198488ea9d'})
def prepare(tmp):
    inputs();precompile(tmp,True)
    for path,pin in FILES.items():
        require(digest(path)==pin,path.name)
        shutil.copyfile(path,tmp/path.name)
        compile_file(tmp,path.stem)
        print('Compiled',path.name,flush=True)
def finish(tmp):
    compile_extra(tmp,'LineBoundary.lean')
    report=check(tmp,'LineBoundary','WindowBridge.LineBoundary')
    report['imports']={p.name:sh for p,sh in FILES.items()}
    saved(SOURCE/'line.json',report)
if __name__=='__main__':
    with tempfile.TemporaryDirectory(prefix='line-check-') as td:
        tmp=Path(td);prepare(tmp);finish(tmp)
