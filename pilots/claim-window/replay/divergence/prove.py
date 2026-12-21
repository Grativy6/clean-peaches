"""Reconstruct only measured, pinned numerical claims and replay with two kernels."""
from native_trace import HERE,W,keep,require,sha,json,tempfile,Path,shutil
from audit import exact,F,audit
from degrees import reference
import sys
sys.path.insert(0,str(HERE.parent/'tolerance'))
from run import saved,compile_file,check
def build():
    actual=json.loads((W/'measured.json').read_bytes())
    n={r['law']:r for r in json.loads((W/'native-stages.json').read_bytes())['rows']}
    a={r['law']:r for r in audit()}
    b={r['law']:r for r in reference()['rows']}
    def scaled(x):
        k=x*10**60
        require(k==int(k),'resolution')
        return str(int(k))
    def flag(x):return 'true' if x else 'false'
    rows=[]
    for r in actual:
        if not r['first']:continue
        law=r['law'];v=n[law];h=a[law];z=b[law];s=r['first']==['sine']
        i=3 if s else 4
        ints=[exact(r['wasm'][i]),exact(v['values'][i])]+[F(int(u),10**38) for u in [h['low'],h['high'],*z['bound']]]
        row=[str(int(law[5:])),flag(s),flag(r['visible']),flag(3 in r['visible']),*map(scaled,ints),flag(z['atDegree']=='room')]
        rows.append('⟨'+', '.join(row)+'⟩')
    t=next(o for o in actual if o['law']=='turn:58')
    u=n['turn:58']
    text=(HERE/'proof.in').read_text()
    word=lambda b:','.join(str(int(x,16)) for x in b)
    for k,v in dict(ROWS=',\n   '.join(rows),END1=word(t['output']),END2=word(u['end']),
                     SINE1=word(t['wasm'][3:4]),SINE2=word(u['values'][3:4])).items():text=text.replace(k,v)
    return text.encode()
if __name__=='__main__':
    data=build()
    with tempfile.TemporaryDirectory(prefix='two-references-') as tmp:
        tmp=Path(tmp)
        (tmp/'FirstDifference.lean').write_bytes(data)
        compile_file(tmp,'FirstDifference')
        evidence=check(tmp,'FirstDifference','WindowBridge.FirstDifference')
        evidence['record']={f:sha((W/f).read_bytes()) for f in ['native-stages.json','measured.json','bounds.json','requested.json']}
        keep(W/'FirstDifference.lean',data)
        saved(W/'intervals.json',evidence)
