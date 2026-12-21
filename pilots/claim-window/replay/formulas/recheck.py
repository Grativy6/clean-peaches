"""Recompile trusted templates and generate proofs only from the constrained numeric reader."""
import os,sys,shutil,re,hashlib,json,subprocess,tempfile
from pathlib import Path
H=Path(__file__).resolve().parent
BASE=H.parents[1]
WORK=BASE/'work/claim-window-formulas'
D=BASE/'work/claim-window-domains'
ARCH=H.parent/'domains'
sys.path.insert(0,str(ARCH))
from integration import A,B,SOURCES,inputs,compile_file,run,require,read,digest,deps,check_main,check_export,saved
EXTRA={B/'Repair.lean':'9ac11e5c79bd355809d9bca9f9cb852db5fddaF583abe5ccef36b74f21151aae'.lower(),
       B/'PALUse.lean':'7a9af314e9440bb3a10690da40204639dc67448dd828192555e627cca1012460',
       B/'AffineHandoff.lean':'202317610b9eaeadbf785e392cbbe37147d8354a1a21c06f8548d6fb89d6eb31',
       A/'QuadraticBudget.lean':'047c6809ccf428875d9bedd1a61094167d0357a446392bbc4cf347839865ef41'}
def prepare(tmp):
    deps(tmp);check_main(tmp)
    require(digest(D/'Domains.lean')==read(D/'certificates.json')['sources']['Domains.lean'],'domain binding')
    for source,h in EXTRA.items():
        require(digest(source)==h,'Changed '+str(source))
        shutil.copyfile(source,tmp/source.name)
        compile_file(tmp,source.stem)
        print('Compiled',source.name,h,flush=True)
    shutil.copyfile(WORK/'Formula.lean',tmp/'Formula.lean')
    run(tmp,'lean','-j2','-DwarningAsError=true','-DautoImplicit=false','-o','Formula.olean','Formula.lean')
    print('Formula compiled',flush=True)

def audit(tmp,stem,entries,extra=()):
    f=tmp/(stem+'.lean')
    compile_file(tmp,stem)
    methods=[]
    for j in entries:
        ns='WindowBridge.'+j['namespace']
        section=f.read_text().split('namespace '+ns+'\n',1)[1].split('\nend '+ns+'\n',1)[0]
        methods.extend(ns+'.'+s for s in re.findall(r'^theorem (\w+)',section,re.M))
        line=('theorem verdict : '+('¬ ' if j['outcome']=='different' else '')+'Keeps returned .'+j['region']+' := by')
        require(line in section and section.count('theorem verdict ')==1,'wrong target')
        require('theorem expansion ' in section and ('theorem shape ' in section)==(j['degree']<=2),'unsupported shape')
    support=['WindowBridge.Formula.'+s for s in re.findall('^theorem (\\w+)',(WORK/'Formula.lean').read_text(),re.M)]
    names=support+methods+list(extra)
    require(len(names)==len(set(names)),'duplicate')
    print('Proofs',len(names),len(methods),'generated',len(support),'library',flush=True)
    (tmp/'Inspect.lean').write_text('import '+stem+'\n'+''.join('#print axioms '+n+'\n' for n in names))
    lines=run(tmp,'lean','Inspect.lean').splitlines()
    require(len(lines)==len(names),'axiom reports')
    for n,line in zip(names,lines):
        require(line.startswith("'"+n+"' ") and ('does not depend on any axioms' in line or
             ('depends on axioms: [' in line and set(line.split('[')[-1].strip(']').split(', '))<=
              {'propext','Classical.choice','Quot.sound'})),line)
    out=tmp/'checked.ndjson'
    # Include all three sets even in a single-domain proof.
    with out.open('wb') as fd:
        run(tmp,'leanexport',stem,'--',*names,*['WindowBridge.Domains.'+n for n in ['Circle','Plane','Space']],output=fd)
    checks=check_export(tmp,out,names)
    print('Accepted',checks,flush=True)
    terms=json.loads(run(tmp,'node',WORK/'bind.cjs',out,tmp/'jobs.json'))
    require(terms['raw']==checks['raw'],'fingerprint binding')
    return dict(sources={f.name:digest(f) for f in [*SOURCES,*EXTRA,D/'Domains.lean',WORK/'Formula.lean',WORK/'polynomial.js',WORK/'bind.cjs']},
          source=digest(f),proofs=checks,axioms=lines,terms=terms)
def batch():
    with tempfile.TemporaryDirectory(prefix='cw-formulas-') as td:
        tmp=Path(td);prepare(tmp)
        run(tmp,'node',WORK/'examples.cjs',tmp)
        info=audit(tmp,'Examples',read(tmp/'jobs.json'))
        saved(H/'proofs.json',info)
        saved(WORK/'checked.json',dict(library=info['sources'],compiled=info['source'],replay=info['proofs'],records=info['terms']['records']))
        print('PASS bound',len(info['terms']['records']),'proofs to typed formulas. All four shared terms agree.')
if __name__=='__main__':batch()
