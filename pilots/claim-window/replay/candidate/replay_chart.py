"""Replay the chart coverage and subdivision proofs from local, pinned files."""
import sys,shutil,tempfile
from pathlib import Path
H=Path(__file__).resolve().parent
W=H.parents[1]/'work/claim-window-candidate'
S=H.parent/'tolerance'
sys.path.insert(0,str(S))
from line import prepare,FILES,AREA
from run import compile_file,compile_extra,check,digest,saved,require
EXTRA=AREA/'PALChords.lean'
PIN='2a41086d824059647076fd37a8e266c49930a2a6d577e02242ed44eb81155bcf'
def pre(tmp):
    prepare(tmp)
    require(digest(EXTRA)==PIN,'chords changed')
    shutil.copyfile(EXTRA,tmp/EXTRA.name)
    compile_file(tmp,'PALChords')
    compile_extra(tmp,'LineBoundary.lean')
    require(digest(tmp/'LineBoundary.lean')=='662ef2a56ddded1dd8507772ad887a7cdcb0302da97214662182231322475cb9','line dependency')
def finish(tmp):
    shutil.copyfile(W/'Candidate.lean',tmp/'Candidate.lean')
    compile_file(tmp,'Candidate')
    report=check(tmp,'Candidate','WindowBridge.Candidate')
    report['imports']={p.name:sh for p,sh in FILES.items()}
    report['imports']['LineBoundary.lean']=digest(tmp/'LineBoundary.lean')
    report['imports'][EXTRA.name]=PIN
    saved(W/'chart.json',report)
if __name__=='__main__':
    with tempfile.TemporaryDirectory(prefix='candidate-proof-') as td:
        root=Path(td);pre(root);finish(root)
