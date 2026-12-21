"""Replay a fixed PAL request and the live-program bridge. Never evaluate an uploaded program here."""
from pathlib import Path
import sys,shutil,tempfile,hashlib,json
H=Path(__file__).resolve().parent
W=H.parents[1]/'work/claim-window-runtime'
prev=H.parent/'tolerance'
sys.path.insert(0,str(prev))
from run import saved,compile_file,check,inputs,precompile,digest,require
from line import AREA,FILES
deps={p:d for p,d in FILES.items() if p.name not in ('Centimetres.lean','ChordInterval.lean')}
deps[AREA/'PALChords.lean']='2a41086d824059647076fd37a8e266c49930a2a6d577e02242ed44eb81155bcf'
def prepare(tmp):
    inputs();precompile(tmp,True)
    for p,d in deps.items():
        require(digest(p)==d,p.name)
        shutil.copyfile(p,tmp/p.name)
        compile_file(tmp,p.stem)
    print('Checked the PAL inputs, coordinates and plane.',flush=True)
def compile_local(tmp,name):
    shutil.copyfile(W/(name+'.lean'),tmp/(name+'.lean'))
    compile_file(tmp,name)
def certify(tmp,name):
    compile_local(tmp,name)
    log=check(tmp,name,'WindowBridge.'+name)
    log['imports']={p.name:d for p,d in deps.items()}
    return log
if __name__=='__main__':
    with tempfile.TemporaryDirectory(prefix='window-program-') as td:
        tmp=Path(td);prepare(tmp);saved(W/'eight.json',certify(tmp,'BinaryCircle'))
